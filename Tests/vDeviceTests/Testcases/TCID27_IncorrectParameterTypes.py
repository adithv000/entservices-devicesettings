"""
/**
 * @file TCID27_IncorrectParameterTypes.py
 * @testcase TCID27_IncorrectParameterTypes
 * @brief Test wrong JSON types without assuming AVInput's parameter names apply.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: malformed ASPECT variants, valid ASPECT and
 *   READ_EDID recovery.
 * @precondition Healthy HDMI0 baseline; ASPECT JSON contract requires a string when `videoDisplay`
 *   is supplied.
 * @details
 *   1. Send ASPECT with `videoDisplay` set separately to an object, array, boolean and null.
 *   2. Require explicit rejection for each malformed request.
 *   3. Send ASPECT with a valid HDMI0 string and READ_EDID.
 * @api_mapping Malformed client inputs should not reach an unintended Display handle; valid
 *   recovery reaches `GetDisplayAspectRatio`.
 * @expected_result Each malformed request returns REJECT_ERROR or
 *   `{"jsonrpc":"2.0","id":1,"result":{"success":false}}`; recovery returns ASPECT_16X9 and
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}`.
 * @pass_criteria All four variants explicitly reject; valid recovery `result` fields match known
 *   aspect/value and A. Types are checked strictly.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; any malformed request returns `{"success":true}` or a
 *   valid-looking aspect via coercion; recovery returns error/`success:false`/`unknown`/wrong data.
 *   Crash also fails.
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


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID27_IncorrectParameterTypes")
    try:
        baseline = current_edid()
        for value in ({}, [], True, None):
            expect_rejected(f"{DISPLAY}.getDisplayAspectRatio", {"videoDisplay": value})
        aspect()
        read_edid(baseline)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID27_IncorrectParameterTypes Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID27_IncorrectParameterTypes Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID27_IncorrectParameterTypes Passed", elapsed_time))
    return True
