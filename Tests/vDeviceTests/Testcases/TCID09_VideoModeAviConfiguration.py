"""Exercise the VIDEO-mode AVI configuration trigger."""

import os
import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    expect_event,
    hotplug,
    listener,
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
    if os.environ.get("DSDISPLAY_DEVICE_OPTIMIZE_STATE") != "VIDEO":
        log_warning(
            "TCID09_VideoModeAviConfiguration Skipped: set "
            "DSDISPLAY_DEVICE_OPTIMIZE_STATE=VIDEO only when DEVICE_OPTIMIZE is "
            "externally confirmed as VIDEO"
        )
        return SKIPPED

    try:
        connection = listener("TCID09")
        try:
            hotplug()
            expect_event(connection, connected=True)
        finally:
            connection.close()
        raise Unavailable(
            "the notification does not expose AVI values; an AIDL trace/readback "
            "must prove CONTENT_TYPE=NOT_SIGNALLED and SCAN_INFORMATION=NO_DATA"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID09_VideoModeAviConfiguration Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID09_VideoModeAviConfiguration Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing("TCID09_VideoModeAviConfiguration Passed", elapsed_time)
    )
    return True
