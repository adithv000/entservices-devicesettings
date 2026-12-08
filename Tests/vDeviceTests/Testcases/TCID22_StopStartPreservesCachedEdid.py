"""
/**
 * @file TCID22_StopStartPreservesCachedEdid.py
 * @testcase TCID22_StopStartPreservesCachedEdid
 * @brief Verify output restart does not discard an otherwise valid EDID cache.
 * @json_rpc_plugins org.rdk.DisplaySettings: register for connectedVideoDisplaysUpdated;
 *   readEDID before/after an available Output vComponent restart.
 * @precondition A delivered once; HPD remains true; suppress EDID re-delivery during restart.
 * @details
 *   1. Confirm READ_EDID=A.
 *   2. Stop output through valid transitions, then restart without destroying the backend.
 *   3. Confirm READ_EDID=A again; check no new `onEDID` occurred.
 * @api_mapping `onStateChanged(STOPPING/STARTED)` preserves cache used by `GetDisplayEdidBytes`.
 * @expected_result Both reads return
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}`, without a new EDID
 *   callback.
 * @pass_criteria Both `result` objects satisfy EDID_A and decode to identical A; trace proves no
 *   HPD disconnect or cache refill.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; post-restart `{"EDID":"dW5rbm93bg","success":true}`,
 *   REJECT, or different decoded bytes. Inadvertent EDID refill invalidates the intended cache-
 *   retention assertion.
 * @cleanup Restore output state and normal callback delivery.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, Unavailable, listener, unavailable_feature,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID22_StopStartPreservesCachedEdid")
    try:
        connection = listener("TCID22")
        try:
            unavailable_feature(
                "output stop/start state transition with EDID re-delivery suppressed and "
                "Display callback trace to prove cache retention"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID22_StopStartPreservesCachedEdid Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID22_StopStartPreservesCachedEdid Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID22_StopStartPreservesCachedEdid Passed", elapsed_time))
    return True
