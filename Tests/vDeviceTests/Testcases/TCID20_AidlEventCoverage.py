"""
/**
 * @file TCID20_AidlEventCoverage.py
 * @testcase TCID20_AidlEventCoverage
 * @brief Exercise every listener method implemented by DS Display, following AVInput TCID22.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: REGISTER/UNREGISTER, READ_EDID and ASPECT; incoming
 *   notifications are emitted by DisplaySettings. Stimuli are Output vComponent HTTP calls, not
 *   JSON-RPC plugin calls.
 * @precondition Output stimulus bindings and Display callback trace available; valid JSON hot-plug
 *   subscription active.
 * @details
 *   1. Inject HPD(false) -> HPD(true) -> EDID(A); verify HPD callbacks and READ_EDID=A.
 *   2. Drive a valid stop/start state sequence after subscription; verify disconnected and
 *     connected notifications.
 *   3. Inject HDCP AUTHENTICATED/VERSION_2_X; verify Display's HDCP callback trace.
 *   4. Inject FRAME_RATE_CHANGED; verify delivery to Display's listener.
 *   5. Finish with READ_EDID and ASPECT health checks.
 * @api_mapping Controller listener
 *   `onHotPlugDetectStateChanged/onEDID/onHDCPStatusChanged/onFrameRateChanged`; event listener
 *   `onStateChanged`.
 * @expected_result Subscription FRAMEWORK_ACK; EDID_A and ASPECT_16X9 health responses.
 *   Notification method: ID_TCID20_display.connectedVideoDisplaysUpdated.
 *   params={"connectedVideoDisplays":[]}, then {"connectedVideoDisplays":["HDMI0"]}.
 *   All five AIDL callbacks must be observed separately.
 * @mapping_reference DSDisplay API mapping.xlsx, rows 12-14: state/HDCP callbacks.
 * @pass_criteria Health `result` fields match known bytes/aspect; event `params` exactly track
 *   disconnected then connected for the registered listener; all five callbacks attributed to
 *   Display. HDCP/frame-rate have no asserted JSON notification.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE, failed subscription, EDID_UNKNOWN/REJECT health
 *   response, missing/wrong event method/array/order. Missing/misattributed AIDL callback fails
 *   even if health JSON is correct.
 * @cleanup Close listener; restore virtual HPD, EDID, VIC, HDCP and output state.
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
    log_info("Running TCID20_AidlEventCoverage")
    try:
        connection = listener("TCID20")
        try:
            unavailable_feature(
                "output stop/start state transitions and Display-attributed trace of all five "
                "AIDL listener callbacks; registered connectedVideoDisplaysUpdated matches "
                "the workbook but does not prove HDCPPROTOCOL_CHANGE"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID20_AidlEventCoverage Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID20_AidlEventCoverage Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID20_AidlEventCoverage Passed", elapsed_time))
    return True
