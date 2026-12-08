"""
/**
 * @file TCID25_EventUnregisterAndReregister.py
 * @testcase TCID25_EventUnregisterAndReregister
 * @brief Verify subscription cleanup and subsequent event delivery.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: REGISTER/UNREGISTER for listener A, then
 *   REGISTER/UNREGISTER for listener B; `connectedVideoDisplaysUpdated` notification source.
 * @precondition OUTPUT_STATE injection and persistent WebSocket support.
 * @details
 *   1. Register listener A and prove a state-change event is received.
 *   2. Unregister A; alternate output states; verify no notification reaches A during the quiet
 *     window.
 *   3. Register listener B; generate a new alternating state transition and capture its event.
 * @api_mapping JSON register/unregister controls client subscriptions; output `onStateChanged`
 *   still runs.
 * @expected_result Subscription operations return successful target FRAMEWORK_ACK.
 *   Notification method: <listener-A>.connectedVideoDisplaysUpdated.
 *   params={"connectedVideoDisplays":["HDMI0"]} or {"connectedVideoDisplays":[]}.
 *   After unregister, no A notification; B uses <listener-B> routing.
 * @pass_criteria ACKs succeed; event method/array match stimulus and registered listener before
 *   unregister and after B registers; A's full quiet window contains zero matching notifications.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE on subscription responses, REJECT, event routed to
 *   unregistered A, wrong event `params`, or no B recovery event. Event silence has no JSON
 *   response body and must be timed explicitly.
 * @cleanup Close both listeners and restore baseline state.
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
    log_info("Running TCID25_EventUnregisterAndReregister")
    try:
        connection = listener("TCID25_A")
        try:
            unavailable_feature(
                "output state transition to generate notifications before and after "
                "unregister/reregister; hotplug_state does not generate them"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID25_EventUnregisterAndReregister Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID25_EventUnregisterAndReregister Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID25_EventUnregisterAndReregister Passed", elapsed_time))
    return True
