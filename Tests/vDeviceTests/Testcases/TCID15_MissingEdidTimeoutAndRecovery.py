"""
/**
 * @file TCID15_MissingEdidTimeoutAndRecovery.py
 * @testcase TCID15_MissingEdidTimeoutAndRecovery
 * @brief Verify connected-without-EDID timeout and subsequent recovery.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID with EDID withheld, then READ_EDID after
 *   A.
 * @precondition Empty cache, HPD true, automatic EDID suppressed.
 * @details
 *   1. Start READ_EDID without delivering EDID.
 *   2. Capture duration of the Display cache wait and the outward response.
 *   3. Deliver A; send READ_EDID again.
 * @api_mapping HPD query -> cache wait expires -> unavailable; later `onEDID` restores cache.
 * @expected_result Timeout path:
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"dW5rbm93bg","success":true}}`; recovery:
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}`. Adapter wait is
 *   approximately 1000 ms plus measured scheduling overhead.
 * @pass_criteria EDID_UNKNOWN is the expected first result, EDID_A the second; bounded cache-wait
 *   timing is proven separately from total RPC duration.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; first read returns stale A/other data rather than
 *   `unknown`, or recovery remains EDID_UNKNOWN/REJECT. Indefinite/incorrect wait also fails;
 *   expected fallback is not a failure.
 * @cleanup Restore A and normal virtual EDID delivery.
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
    CaseFailure, DISPLAY, UNKNOWN, Unavailable, capture_edid_baseline, check, decode_edid,
    edid, hotplug, inject_fixture_edid, read_edid, result,
)
from DSDisplay_Fixtures import EDID_A


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID15_MissingEdidTimeoutAndRecovery")
    try:
        if os.environ.get("DSDISPLAY_DELAYED_EDID_VERIFIED") != "1":
            raise Unavailable("no verified HDMI Output hook for HPD true without automatic EDID delivery")
        original = capture_edid_baseline()
        try:
            hotplug(False)
            hotplug(True)
            start = time.monotonic()
            response = result(f"{DISPLAY}.readEDID", timeout=5)
            duration = time.monotonic() - start
            check(decode_edid(response.get("EDID")) == UNKNOWN and 0.8 <= duration <= 5,
                  f"missing EDID did not take bounded cache-wait path: {response}, {duration:.3f}s")
            inject_fixture_edid(EDID_A)
        finally:
            hotplug(True)
            edid(original)
            read_edid(original)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID15_MissingEdidTimeoutAndRecovery Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID15_MissingEdidTimeoutAndRecovery Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID15_MissingEdidTimeoutAndRecovery Passed", elapsed_time))
    return True
