"""Query the HDMI0 aspect ratio through the mapped VIC property path."""

import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    aspect,
    capture_edid_baseline,
)
from DSDisplay_Utils import (
    SKIPPED,
    StimulusUnavailable,
    log_error,
    log_info,
    log_success,
    log_warning,
    log_with_timing,
)


def run_test():
    start_time = time.perf_counter()
    log_info("Establishing the sink before querying its aspect ratio")
    try:
        capture_edid_baseline()
        response = aspect(expected=None, video_display="HDMI0")
        log_info(f"Aspect ratio response: {response}")
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID06_DisplayAspectRatio Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID06_DisplayAspectRatio Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID06_DisplayAspectRatio Passed", elapsed_time))
    return True
