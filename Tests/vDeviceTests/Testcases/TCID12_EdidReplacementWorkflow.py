"""
/**
 * @file TCID12_EdidReplacementWorkflow.py
 * @testcase TCID12_EdidReplacementWorkflow
 * @brief Verify a new sink EDID replaces the previous cached value.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID before/after replacement and REPEATER
 *   after B.
 * @precondition Distinct valid 256-byte fixtures A and B; HDMI0 connected.
 * @details
 *   1. Inject A; verify READ_EDID returns A.
 *   2. Inject B for the same output; wait for its Display callback.
 *   3. Verify READ_EDID returns B; send REPEATER to exercise parsing of B.
 * @api_mapping `onEDID(A/B)` -> per-output cache -> raw and parsed Display getters.
 * @expected_result Reads change from
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}` to the same envelope
 *   with `"EDID":"<base64(B)>"`; REPEATER returns
 *   `{"result":{"HdcpRepeater":false,"success":true}}` in the standard response envelope.
 * @pass_criteria First EDID decodes to A, second to distinct B; repeater fields match REPEATER_OK
 *   and B is successfully parsed.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; EDID_UNKNOWN, REJECT, second response still decodes to
 *   A, or mixed/wrong bytes. B parser failure also fails despite REPEATER_OK.
 * @cleanup Restore A.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, Unavailable, capture_edid_baseline, edid, inject_fixture_edid, repeater,
)
from DSDisplay_Fixtures import EDID_A, EDID_B


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID12_EdidReplacementWorkflow")
    try:
        original = capture_edid_baseline()
        try:
            inject_fixture_edid(EDID_A)
            inject_fixture_edid(EDID_B)
            repeater()
        finally:
            edid(original)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID12_EdidReplacementWorkflow Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID12_EdidReplacementWorkflow Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID12_EdidReplacementWorkflow Passed", elapsed_time))
    return True
