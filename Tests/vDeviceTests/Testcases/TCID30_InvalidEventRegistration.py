"""
/**
 * @file TCID30_InvalidEventRegistration.py
 * @testcase TCID30_InvalidEventRegistration
 * @brief Probe malformed event-registration responses and establish a valid listener.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: malformed REGISTER variants and valid REGISTER.
 * @precondition Persistent event transport available; known valid event is
 *   `connectedVideoDisplaysUpdated`.
 * @details
 *   1. Attempt registration with an empty event name, missing event field, and null listener ID,
 *     separately.
 *   2. Accept explicit rejection or the target's integer status 0 without failing this testcase;
 *     status 0 does not prove the malformed request was rejected.
 *   3. Establish a valid listener. Skip recovery-event verification because this branch has no
 *      verified output-state transition stimulus for `onStateChanged`.
 * @api_mapping Thunder JSON event registration boundary. A recovery notification is not asserted.
 * @expected_result Malformed registrations return valid responses; integer `result: 0` is treated
 *   as non-failure but is not evidence of rejection. A valid listener subscription is accepted.
 * @pass_criteria This testcase does not claim a pass while the required state-transition stimulus
 *   is unavailable; after malformed-response checks and listener setup, it returns SKIPPED.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; malformed registration has an invalid response or
 *   valid listener registration fails. A transport failure alone is not evidence of rejection.
 * @cleanup Close the listener established for the valid event.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, DISPLAY, Unavailable, listener, rpc, unavailable_feature,
)


def check_malformed_registration(params):
    response = rpc(f"{DISPLAY}.register", params)
    if "error" in response:
        return

    result = response.get("result")
    if type(result) is int and result == 0:
        log_warning(
            f"Malformed register request returned result: 0; treating it as non-failure, "
            f"not as proof of rejection: {params}"
        )
        return

    if isinstance(result, dict) and result.get("success") is False:
        return

    raise CaseFailure(f"register returned an unexpected response for {params}: {response}")


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID30_InvalidEventRegistration")
    try:
        for params in (
            {"event": "", "id": "ID_invalid_empty"},
            {"id": "ID_invalid_missing"},
            {"event": "connectedVideoDisplaysUpdated", "id": None},
        ):
            check_malformed_registration(params)
        connection = listener("TCID30")
        try:
            unavailable_feature(
                "output state transition for a correctly routed recovery notification; "
                "hotplug_state cannot supply the required onStateChanged event"
            )
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID30_InvalidEventRegistration Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID30_InvalidEventRegistration Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID30_InvalidEventRegistration Passed", elapsed_time))
    return True
