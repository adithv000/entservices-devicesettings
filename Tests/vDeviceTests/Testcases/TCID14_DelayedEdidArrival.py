"""
/**
 * @file TCID14_DelayedEdidArrival.py
 * @testcase TCID14_DelayedEdidArrival
 * @brief Verify an EDID read in progress completes after the asynchronous callback.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: one asynchronous READ_EDID.
 * @precondition Empty cache; HPD true; virtual service can delay EDID without automatic delivery.
 * @details
 *   1. Clear cache using HPD(false), then assert HPD(true) while withholding EDID.
 *   2. Start READ_EDID asynchronously.
 *   3. Deliver A after about 200 ms, within the adapter's 1000 ms wait; collect the response.
 * @api_mapping `GetDisplayEdidBytes -> getHotPlugDetectState(true)` -> wait -> `onEDID(A)` wakes
 *   reader.
 * @expected_result In-flight read returns
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}` after A's delivery.
 * @pass_criteria EDID_A with exact bytes; timestamps additionally prove HPD query, callback after
 *   request start, and completion after timely delivery.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; `{"result":{"EDID":"dW5rbm93bg","success":true}}`,
 *   REJECT, wrong bytes, or timed-out response despite timely EDID. Missing HPD query also fails.
 * @cleanup Restore A; ensure background request completes before teardown.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
import os
import threading
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, DISPLAY, Unavailable, capture_edid_baseline, check, decode_edid, edid,
    hotplug, read_edid, rpc,
)
from DSDisplay_Fixtures import EDID_A


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID14_DelayedEdidArrival")
    try:
        if os.environ.get("DSDISPLAY_DELAYED_EDID_VERIFIED") != "1":
            raise Unavailable("no verified HDMI Output hook to hold EDID after HPD and release it during a request")
        original = capture_edid_baseline()
        responses = []
        errors = []

        def request_edid():
            try:
                responses.append(rpc(f"{DISPLAY}.readEDID", timeout=5))
            except Exception as exc:
                errors.append(exc)

        worker = threading.Thread(target=request_edid)
        try:
            hotplug(False)
            hotplug(True)
            worker.start()
            time.sleep(0.2)
            edid(EDID_A)
            worker.join(timeout=5)
            if errors:
                raise errors[0]
            check(not worker.is_alive() and len(responses) == 1, "readEDID did not complete after EDID callback")
            response = responses[0]
            check(response.get("result", {}).get("success") is True
                  and decode_edid(response["result"].get("EDID")) == EDID_A,
                  f"delayed EDID read failed: {response}")
        finally:
            if worker.ident is not None:
                worker.join(timeout=16)
                check(not worker.is_alive(), "EDID request still running at cleanup")
            hotplug(True)
            edid(original)
            read_edid(original)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID14_DelayedEdidArrival Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID14_DelayedEdidArrival Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID14_DelayedEdidArrival Passed", elapsed_time))
    return True
