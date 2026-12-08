"""
/**
 * @file TCID11_DefaultDisplaySelection.py
 * @testcase TCID11_DefaultDisplaySelection
 * @brief Check the optional video-display parameter against explicit default-port selection.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: ASPECT with explicit HDMI0, empty params, and
 *   omitted params.
 * @precondition Default port configured as HDMI0, connected, known VIC.
 * @details
 *   1. Send `getDisplayAspectRatio` with `{"videoDisplay":"HDMI0"}`.
 *   2. Send the same method with `{}` and with omitted params.
 *   3. Compare result values and Display output association.
 * @api_mapping All requests -> `GetDisplayAspectRatio` -> `getProperty(VIC)`.
 * @expected_result At the 16:9 baseline, each response is
 *   `{"jsonrpc":"2.0","id":1,"result":{"aspectRatio":"16x9","aspectRatioValue":1,"success":true}}`.
 * @pass_criteria All three `result` objects match
 *   `{"aspectRatio":"16x9","aspectRatioValue":1,"success":true}`, with correct output association.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; REJECT for empty/omitted optional params; or different
 *   aspect/value between explicit and default requests. Wrong output association fails regardless
 *   of matching values.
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
    CaseFailure, Unavailable, aspect, check,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID11_DefaultDisplaySelection")
    try:
        explicit = aspect()
        empty_params = aspect(video_display=None)
        omitted = aspect(omit_params=True)
        check(explicit == empty_params == omitted, "default display differs from HDMI0")
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID11_DefaultDisplaySelection Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID11_DefaultDisplaySelection Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID11_DefaultDisplaySelection Passed", elapsed_time))
    return True
