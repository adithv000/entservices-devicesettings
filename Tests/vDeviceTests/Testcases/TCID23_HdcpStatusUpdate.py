"""
/**
 * @file TCID23_HdcpStatusUpdate.py
 * @testcase TCID23_HdcpStatusUpdate
 * @brief Cover Display's HDCP status/version callback variants.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: READ_EDID and ASPECT health checks only. HDCP
 *   stimuli use Output vComponent HTTP; Display's HDCP COM-RPC callback is not a JSON-RPC plugin
 *   response.
 * @precondition Output HDCP injection and Display-attributed callback/status-conversion tracing
 *   available.
 * @details
 *   1. Inject UNKNOWN, UNAUTHENTICATED, AUTHENTICATION_IN_PROGRESS, AUTHENTICATION_FAILURE and
 *     AUTHENTICATED.
 *   2. For authenticated status, exercise VERSION_1_X and VERSION_2_X; also test UNDEFINED version.
 *   3. Verify mapped DS status and shared-version update where trace exposes them; read EDID/ASPECT
 *     afterward.
 * @api_mapping `onHDCPStatusChanged` -> Display status conversion/shared cache -> DS Display HDCP
 *   notification dispatch.
 * @mapping_reference DSDisplay API mapping.xlsx, row 14: onHDCPStatusChanged ->
 *   dsDISPLAY_HDCPPROTOCOL_CHANGE. The workbook supplies no JSON notification name
 *   for this callback; connectedVideoDisplaysUpdated must not be used as HDCP evidence.
 * @expected_result Health responses are
 *   `{"jsonrpc":"2.0","id":1,"result":{"EDID":"<base64(A)>","success":true}}` and ASPECT_16X9. **No
 *   JSON HDCP response/event is expected.** Non-JSON statuses map to DS UNPOWERED, UNAUTHENTICATED,
 *   INPROGRESS, AUTHENTICATIONFAILURE, AUTHENTICATED; version is 2X only for AUTHENTICATED +
 *   VERSION_2_X, otherwise 1X.
 * @pass_criteria EDID_A/ASPECT_16X9 health responses match; separately record every callback
 *   variant and its correct conversion. JSON health alone cannot prove HDCP coverage.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; EDID_UNKNOWN, REJECT or wrong health aspect/value.
 *   Missing/wrong HDCP callback conversion or listener attribution also fails; absence of an
 *   unimplemented JSON HDCP event is not a failure.
 * @cleanup Restore initial virtual HDCP state.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, Unavailable, unavailable_feature,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID23_HdcpStatusUpdate")
    try:
        unavailable_feature(
            "HDCP baseline status/version readback and Display-attributed callback/conversion "
            "trace; hdcp_status injection and JSON health checks alone cannot prove coverage "
            "or restore the initial HDCP state; workbook row 14 specifies no JSON HDCP notification"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID23_HdcpStatusUpdate Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID23_HdcpStatusUpdate Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID23_HdcpStatusUpdate Passed", elapsed_time))
    return True
