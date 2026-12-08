"""
/**
 * @file TCID18_GameVideoRoundTripWorkflow.py
 * @testcase TCID18_GameVideoRoundTripWorkflow
 * @brief Validate GAME/VIDEO reapplication through mapped connection notifications.
 * @json_rpc_plugins org.rdk.DisplaySettings: register for connectedVideoDisplaysUpdated.
 * @precondition Verified external mode setup/restoration and alternating output-state controls exist.
 * @details
 *   1. Register a persistent listener for connectedVideoDisplaysUpdated.
 *   2. When supported, drive a real output STARTED transition via RAFT.
 *   3. Observe the mapped notification and Request(currentState) setter trace.
 *   4. Verify AVI properties separately; the notification has no AVI value fields.
 * @api_mapping DSDisplay API mapping.xlsx, rows 8/9:
 *   connectedVideoDisplaysUpdated -> Request(currentState) ->
 *   SetAVIContentType / SetAVIScanInformation -> output getProperty / controller setProperty.
 * @expected_result Notification method: ID_TCID18_display.connectedVideoDisplaysUpdated.
 *   params={"connectedVideoDisplays":["HDMI0"]}; no request ID.
 *   Expected non-JSON property pairs (3,2) -> (-1,0) -> (3,2).
 * @pass_criteria Matching notification plus actual setter trace and property readback.
 * @failure_criteria Registration failure, malformed/missing event or wrong setter/readback.
 * @availability Registration is exercised; the full case remains SKIPPED because
 *   the supplied four RAFT commands do not provide the necessary state/readback controls.
 * @cleanup Close the persistent listener; no mode/property mutation is attempted.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_warning, log_with_timing,
)
from DSDisplay_Helpers import CaseFailure, Unavailable, listener


def run_test():
    start_time = time.perf_counter()
    log_info("Step 1: register for connectedVideoDisplaysUpdated (TCID18)")
    try:
        connection = listener("TCID18")
        try:
            elapsed_time = time.perf_counter() - start_time
            log_warning(log_with_timing(
                "TCID18_GameVideoRoundTripWorkflow Skipped: registration verified, but RAFT has no verified "
                "external GAME/VIDEO setup/restoration, alternating output states and AVI readback; "
                "connectedVideoDisplaysUpdated alone cannot prove AVI application",
                elapsed_time,
            ))
            return SKIPPED
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID18_GameVideoRoundTripWorkflow Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID18_GameVideoRoundTripWorkflow Failed: {exc}")
        return False
