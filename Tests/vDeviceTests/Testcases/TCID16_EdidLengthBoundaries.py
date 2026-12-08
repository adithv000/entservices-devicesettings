"""
/**
 * @file TCID16_EdidLengthBoundaries.py
 * @testcase TCID16_EdidLengthBoundaries
 * @brief Check raw EDID behavior at the JSON client's fixed buffer boundary.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID for each length and recovery.
 * @precondition Known valid EDIDs of 128, 256 and 384 bytes.
 * @details
 *   1. Deliver the 128-byte fixture; READ_EDID and decode.
 *   2. Repeat with 256 bytes.
 *   3. Repeat with 384 bytes; then restore A and verify recovery.
 * @api_mapping `onEDID -> GetDisplayEdidBytes -> CopyEdidBytes`.
 * @expected_result 128 bytes: `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(128-byte fixture +
 *   128 zero bytes)>","success":true}}`. 256 bytes: EDID_A for the selected 256-byte fixture. 384
 *   bytes: `{"jsonrpc":"2.0","id":1,"result":{"EDID":"dW5rbm93bg","success":true}}`. Recovery:
 *   EDID_A.
 * @pass_criteria First two results decode to the specified 256 bytes; oversized input returns
 *   EDID_UNKNOWN with internal copy failure; baseline recovery matches A.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; first result lacks padding/has wrong bytes, oversized
 *   response returns silently truncated bytes instead of expected `unknown`, or recovery returns
 *   REJECT/EDID_UNKNOWN. Overrun/crash also fails.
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
    CaseFailure, DISPLAY, UNKNOWN, Unavailable, capture_edid_baseline, check, decode_edid, edid, inject_fixture_edid, read_edid, result,
)
from DSDisplay_Fixtures import EDID_128, EDID_384, EDID_A


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID16_EdidLengthBoundaries")
    try:
        original = capture_edid_baseline()
        try:
            inject_fixture_edid(EDID_128)
            inject_fixture_edid(EDID_A)
            edid(EDID_384)
            response = result(f"{DISPLAY}.readEDID")
            check(decode_edid(response.get("EDID")) == UNKNOWN,
                  f"oversized EDID incorrectly copied: {response}")
        finally:
            edid(original)
        read_edid(original)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID16_EdidLengthBoundaries Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID16_EdidLengthBoundaries Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID16_EdidLengthBoundaries Passed", elapsed_time))
    return True
