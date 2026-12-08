"""Verify the connected sink notification produced by the RAFT hotplug command."""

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
    log_info("Registering for connectedVideoDisplaysUpdated")
    try:
        connection = listener("TCID02")
        try:
            hotplug()
            event = expect_event(connection, connected=True)
            log_info(f"Connected display notification: {event}")
        finally:
            connection.close()
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID02_ConnectedSinkNotification Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID02_ConnectedSinkNotification Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing("TCID02_ConnectedSinkNotification Passed", elapsed_time)
    )
    return True
