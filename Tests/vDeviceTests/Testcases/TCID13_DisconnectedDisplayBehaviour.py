"""
/**
 * @file TCID13_DisconnectedDisplayBehaviour.py
 * @testcase TCID13_DisconnectedDisplayBehaviour
 * @brief Check disconnected behavior and stale-EDID invalidation.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID, REPEATER and ASPECT while disconnected
 *   and after recovery.
 * @precondition A cached; virtual HPD is reflected by the client's connection-check path, and a
 *   supported output-state transition can invalidate the client's connection cache.
 * @details
 *   1. Inject HPD(false); wait for Display's callback. Drive the corresponding supported stop
 *     transition to invalidate DisplaySettings' connection cache before checking its disconnected
 *     guards.
 *   2. Send READ_EDID, REPEATER and ASPECT.
 *   3. Inject HPD(true), then A; drive the supported restart transition to refresh the client cache
 *     and verify normal reads recover.
 * @api_mapping `onHotPlugDetectStateChanged(false)` clears cache; READ_EDID cache miss ->
 *   controller `getHotPlugDetectState`.
 * @expected_result Disconnected read:
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"dW5rbm93bg","success":true}}`. Repeater:
 *   REJECT_ERROR or `{"jsonrpc":"2.0","id":1,"result":{"HdcpRepeater":false,"success":false}}`.
 *   Aspect: REJECT_ERROR or `{"jsonrpc":"2.0","id":1,"result":{"success":false}}`. Recovery:
 *   EDID_A, REPEATER_OK and ASPECT_16X9.
 * @pass_criteria Expected disconnected fallback and both explicit rejections occur; recovery
 *   `result` objects are `{"EDID":"<base64(A)>","success":true}`,
 *   `{"HdcpRepeater":false,"success":true}`, and
 *   `{"aspectRatio":"16x9","aspectRatioValue":1,"success":true}`.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; disconnected read instead returns A; disconnected
 *   repeater/aspect return `{"success":true}`; or recovery still returns EDID_UNKNOWN/REJECT.
 *   Expected disconnected `success:false` is not a failure.
 * @cleanup Restore connected baseline and A.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
import os
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, DISPLAY, UNKNOWN, Unavailable, aspect, check, current_edid, decode_edid, edid, expect_rejected, hotplug, read_edid, require_verified, result,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID13_DisconnectedDisplayBehaviour")
    try:
        if os.environ.get("DSDISPLAY_HPD_DISCONNECT_VERIFIED") != "1":
            raise Unavailable("Milestone4 hotplug_state only documents connected=true; disconnect not verified")
        require_verified("output stop/start transition to invalidate DisplaySettings connection cache")
        baseline = current_edid()
        try:
            hotplug(False)
            response = result(f"{DISPLAY}.readEDID")
            check(decode_edid(response.get("EDID")) == UNKNOWN, f"stale EDID after disconnect: {response}")
            expect_rejected(f"{DISPLAY}.isConnectedDeviceRepeater")
            expect_rejected(f"{DISPLAY}.getDisplayAspectRatio", {"videoDisplay": "HDMI0"})
        finally:
            hotplug(True)
            edid(baseline)
        read_edid(baseline)
        aspect()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID13_DisconnectedDisplayBehaviour Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID13_DisconnectedDisplayBehaviour Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID13_DisconnectedDisplayBehaviour Passed", elapsed_time))
    return True
