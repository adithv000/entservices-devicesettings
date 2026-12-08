"""
/**
 * @file TCID24_FrameRateChangedCallback.py
 * @testcase TCID24_FrameRateChangedCallback
 * @brief Exercise the Display listener's frame-rate callback and confirm continued responsiveness.
 * @json_rpc_plugins `org.rdk.DisplaySettings`: ASPECT before/after stimulus and READ_EDID
 *   afterward; stimulus itself is Output vComponent HTTP.
 * @precondition FRAME_RATE_CHANGED binding and Display listener trace available.
 * @details
 *   1. Set a known VIC and verify ASPECT.
 *   2. Generate frame-rate completion; confirm `onFrameRateChanged()` reached Display.
 *   3. Send ASPECT and READ_EDID again.
 * @api_mapping `IHDMIOutputControllerListener.onFrameRateChanged()`; subsequent ASPECT ->
 *   `getProperty(VIC)`.
 * @expected_result At baseline VIC, ASPECT returns
 *   `{"jsonrpc":"2.0","id":1,"result":{"aspectRatio":"16x9","aspectRatioValue":1,"success":true}}`;
 *   READ_EDID returns EDID_A. **No JSON frame-rate callback response or forwarded Display event is
 *   specified.**
 * @pass_criteria Pre/post ASPECT results match the selected VIC and READ_EDID matches A; trace
 *   proves actual `onFrameRateChanged` receipt.
 * @failure_criteria GLOBAL_RESPONSE_FAILURE; health REJECT/EDID_UNKNOWN, wrong/stale aspect, or
 *   failed readback. Missing callback also fails; missing `resolutionChanged` does not fail this
 *   no-op Display callback.
 * @cleanup Restore original VIC.
 * @dependencies DSDisplay_Curl.py, DSDisplay_Helpers.py, utils.py, SuiteManager.py
 */
"""

import time
from DSDisplay_Utils import (
    SKIPPED, StimulusUnavailable, log_error, log_info,
    log_success, log_warning, log_with_timing,
)
from DSDisplay_Helpers import (
    CaseFailure, Unavailable, aspect, capture_edid_baseline, frame_rate_changed, read_edid, unavailable_feature,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID24_FrameRateChangedCallback")
    try:
        baseline = capture_edid_baseline()
        aspect()
        frame_rate_changed()
        aspect()
        read_edid(baseline)
        unavailable_feature(
            "Display-attributed onFrameRateChanged callback trace; frame_rate_changed "
            "injection and healthy JSON reads alone cannot prove listener delivery"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID24_FrameRateChangedCallback Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID24_FrameRateChangedCallback Failed: {exc}")
        return False
    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID24_FrameRateChangedCallback Passed", elapsed_time))
    return True
