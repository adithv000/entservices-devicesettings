"""Exercise the GAME-mode AVI configuration trigger."""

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
    if os.environ.get("DSDISPLAY_DEVICE_OPTIMIZE_STATE") != "GAME":
        log_warning(
            "TCID08_GameModeAviConfiguration Skipped: set "
            "DSDISPLAY_DEVICE_OPTIMIZE_STATE=GAME only when DEVICE_OPTIMIZE is "
            "externally confirmed as GAME"
        )
        return SKIPPED

    try:
        connection = listener("TCID08")
        try:
            hotplug()
            expect_event(connection, connected=True)
        finally:
            connection.close()
        raise Unavailable(
            "the notification does not expose AVI values; an AIDL trace/readback "
            "must prove CONTENT_TYPE=GAME and SCAN_INFORMATION=UNDERSCAN"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID08_GameModeAviConfiguration Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID08_GameModeAviConfiguration Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing("TCID08_GameModeAviConfiguration Passed", elapsed_time)
    )
    return True
