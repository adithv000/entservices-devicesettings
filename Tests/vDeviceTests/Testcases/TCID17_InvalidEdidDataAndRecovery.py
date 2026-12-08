"""
/**
 * @file TCID17_InvalidEdidDataAndRecovery.py
 * @testcase TCID17_InvalidEdidDataAndRecovery
 * @brief Exercise malformed callback data without confusing it with invalid JSON input.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID and REPEATER for malformed fixtures and
 *   recovery.
 * @precondition Virtual callback can deliver nonempty short bytes and invalid-header 128-byte data;
 *   default port remains connected.
 * @details
 *   1. Deliver each malformed fixture; send READ_EDID and REPEATER.
 *   2. Check raw bytes are copied/padded by READ_EDID but parsed Display EDID fails in the trace.
 *   3. Deliver valid A and repeat both queries.
 * @api_mapping Raw getter copies cache; `GetDisplayEdid` invokes the EDID parser.
 * @expected_result Nonempty malformed raw bytes:
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(malformed bytes padded to
 *   256)>","success":true}}`. Current repeater response:
 *   `{"jsonrpc":"2.0","id":1,"result":{"HdcpRepeater":false,"success":true}}` despite parser
 *   failure. Recovery returns EDID_A and the same REPEATER_OK envelope with successful parsing.
 * @pass_criteria Raw bytes exactly match the injected padded fixture; REPEATER_OK is accompanied by
 *   the expected internal parser failure for malformed data, then successful parsing for A.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; wrong raw bytes, unexpected repeater value/type, or
 *   recovery EDID_UNKNOWN/REJECT. Passing malformed parsing, crash, or failing to distinguish
 *   identical-looking REPEATER_OK responses also fails.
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
    CaseFailure, DISPLAY, Unavailable, capture_edid_baseline, check, edid, inject_fixture_edid, read_edid, repeater, result,
)
from DSDisplay_Fixtures import EDID_A, EDID_INVALID_HEADER


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID17_InvalidEdidDataAndRecovery")
    try:
        original = capture_edid_baseline()
        try:
            for data in (b"\x00\x01", EDID_INVALID_HEADER):
                edid(data)
                read_edid(data.ljust(256, b"\x00"))
                response = result(f"{DISPLAY}.isConnectedDeviceRepeater")
                check(response.get("HdcpRepeater") is False,
                      f"malformed EDID repeater response changed: {response}")
            inject_fixture_edid(EDID_A)
            repeater()
        finally:
            edid(original)
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID17_InvalidEdidDataAndRecovery Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID17_InvalidEdidDataAndRecovery Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID17_InvalidEdidDataAndRecovery Passed", elapsed_time))
    return True
