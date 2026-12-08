"""
/**
 * @file TCID26_InvalidVideoDisplayAndRecovery.py
 * @testcase TCID26_InvalidVideoDisplayAndRecovery
 * @brief Reject an unknown display without breaking subsequent valid requests.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: invalid ASPECT, valid ASPECT and READ_EDID.
 * @precondition HDMI0 connected; choose a name confirmed absent from configured video ports.
 * @details
 *   1. Send ASPECT with `videoDisplay:"__invalid_display__"`.
 *   2. Verify explicit rejection, not transport failure.
 *   3. Send valid ASPECT and READ_EDID.
 * @api_mapping Client connection/handle guard rejects unknown name; recovery reaches Display
 *   `getProperty(VIC)`.
 * @expected_result Invalid display: REJECT_ERROR or
 *   `{"jsonrpc":"2.0","id":1,"result":{"success":false}}`. Recovery:
 *   `{"jsonrpc":"2.0","id":1,"result":{"aspectRatio":"16x9","aspectRatioValue":1,"success":true}}`
 *   and EDID_A.
 * @pass_criteria Explicit invalid-name rejection followed by exact positive ASPECT_16X9 and EDID_A;
 *   expected `success:false` is a pass.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; invalid response has `{"success":true}`, or valid
 *   recovery returns REJECT/EDID_UNKNOWN/wrong aspect. A transport timeout is not accepted as the
 *   negative rejection.
 * @cleanup None beyond common teardown.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, DISPLAY, Unavailable, aspect, current_edid, expect_rejected, read_edid,
)

INVALID_NAME = "__invalid_display__"


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID26_InvalidVideoDisplayAndRecovery")
    try:
        baseline = current_edid()
        expect_rejected(f"{DISPLAY}.getDisplayAspectRatio", {"videoDisplay": INVALID_NAME})
        aspect()
        read_edid(baseline)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID26_InvalidVideoDisplayAndRecovery Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID26_InvalidVideoDisplayAndRecovery Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID26_InvalidVideoDisplayAndRecovery Passed", elapsed_time))
    return True
