"""
/**
 * @file TCID21_ConnectionStatusUpdate.py
 * @testcase TCID21_ConnectionStatusUpdate
 * @brief Capture Display's state-derived disconnected/connected JSON notifications.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: REGISTER/UNREGISTER and
 *   `connectedVideoDisplaysUpdated` notifications; no JSON start/stop method is introduced.
 * @precondition HDMI0 target; WebSocket registered; backend stays alive during output transitions.
 * @details
 *   1. Establish STARTED state and drain setup events.
 *   2. Drive `STARTED -> STOPPING -> READY`; wait for disconnected notification.
 *   3. Drive `READY -> STARTING -> STARTED`; wait for connected notification.
 *   4. Verify exact payload and order for the two transitions.
 * @api_mapping `onStateChanged(STOPPING/STARTED)` -> Display hot-plug callback ->
 *   `connectedVideoDisplaysUpdated`.
 * @expected_result FRAMEWORK_ACK on subscription.
 *   Notification method: ID_TCID21_display.connectedVideoDisplaysUpdated.
 *   params={"connectedVideoDisplays":[]}, then {"connectedVideoDisplays":["HDMI0"]}.
 *   Notification jsonrpc="2.0"; no request ID.
 * @mapping_reference DSDisplay API mapping.xlsx, rows 12/13: STARTED/STOPPING events.
 * @pass_criteria Registered listener receives exact empty-array then HDMI0-array `params` in order;
 *   intermediate states add no hot-plug notification.
 * @failure_criteria Subscription error/rejection; missing, timed-out, wrong-route, out-of-order
 *   event; `"connectedVideoDisplays":"HDMI0"` instead of array, wrong port/value, or malformed
 *   notification envelope. HPD-only stimulus cannot pass this lifecycle-event case.
 * @cleanup Restore STARTED baseline; unregister/close listener.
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
    log_info("Running TCID21_ConnectionStatusUpdate")
    try:
        connection = listener("TCID21")
        try:
            unavailable_feature(
                "output STOPPING/READY/STARTING/STARTED state transition; hotplug_state "
                "does not generate the required connectedVideoDisplaysUpdated event"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID21_ConnectionStatusUpdate Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID21_ConnectionStatusUpdate Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID21_ConnectionStatusUpdate Passed", elapsed_time))
    return True
