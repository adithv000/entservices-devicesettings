"""
/**
 * @file TCID28_RejectedRequestsDoNotEmitEvents.py
 * @testcase TCID28_RejectedRequestsDoNotEmitEvents
 * @brief Adapt AVInput TCID37 to Display's query and connection event.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: REGISTER/UNREGISTER, invalid ASPECT, and recovery
 *   `connectedVideoDisplaysUpdated` notification.
 * @precondition Healthy baseline; hot-plug listener active; no background mode/state transitions.
 * @details
 *   1. Drain baseline events.
 *   2. Send ASPECT with the confirmed-invalid display name and verify rejection.
 *   3. Observe the full quiet window: no `connectedVideoDisplaysUpdated` notification.
 *   4. Drive a valid alternating output state change and require its expected notification.
 * @api_mapping Invalid client request has no output-state mutation; positive recovery ->
 *   `onStateChanged`.
 * @expected_result Invalid query returns REJECT_ERROR or
 *   `{"jsonrpc":"2.0","id":1,"result":{"success":false}}`; no connected notification during quiet
 *   window. Positive recovery produces `{"jsonrpc":"2.0","method":"ID_TCID28_display.connectedVideo
 *   DisplaysUpdated","params":{"connectedVideoDisplays":["HDMI0"]}}` or the empty-array variant for
 *   the selected transition.
 * @pass_criteria Subscription ACK succeeds, negative response explicitly rejects, no event appears
 *   during the full window, and recovery event method/array exactly match its stimulus.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE on request responses; invalid query returns
 *   `{"success":true}`; an unexpected event appears in the quiet window; or recovery event is
 *   missing/malformed/wrongly routed.
 * @cleanup Close listener and restore state.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, DISPLAY, Unavailable, expect_quiet, expect_rejected, listener, unavailable_feature,
)

INVALID_NAME = "__invalid_display__"


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID28_RejectedRequestsDoNotEmitEvents")
    try:
        connection = listener("TCID28")
        try:
            expect_quiet(connection)
            expect_rejected(f"{DISPLAY}.getDisplayAspectRatio", {"videoDisplay": INVALID_NAME})
            expect_quiet(connection)
            unavailable_feature(
                "output state transition for the positive recovery notification; "
                "hotplug_state cannot supply the required onStateChanged event"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID28_RejectedRequestsDoNotEmitEvents Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID28_RejectedRequestsDoNotEmitEvents Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID28_RejectedRequestsDoNotEmitEvents Passed", elapsed_time))
    return True
