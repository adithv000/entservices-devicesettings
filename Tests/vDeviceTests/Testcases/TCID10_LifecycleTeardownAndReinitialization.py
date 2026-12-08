"""Verify teardown, reactivation, and sink fixture recovery."""

import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    capture_edid_baseline,
    check,
    read_edid,
)
from DSDisplay_Utils import (
    PLUGIN_INIT_WAIT,
    SKIPPED,
    StimulusUnavailable,
    activate_plugin,
    deactivate_plugin,
    log_error,
    log_info,
    log_success,
    log_warning,
    log_with_timing,
)


DEVICE_SETTINGS = "org.rdk.DeviceSettings"
DISPLAY_SETTINGS = "org.rdk.DisplaySettings"


def run_test():
    start_time = time.perf_counter()
    log_info("Verifying EDID before the lifecycle restart")
    try:
        expected = capture_edid_baseline()
        read_edid(expected)

        check(
            deactivate_plugin(DISPLAY_SETTINGS),
            "DisplaySettings deactivation failed",
        )
        check(
            deactivate_plugin(DEVICE_SETTINGS),
            "DeviceSettings deactivation failed",
        )
        check(activate_plugin(DEVICE_SETTINGS), "DeviceSettings reactivation failed")
        time.sleep(PLUGIN_INIT_WAIT)
        check(activate_plugin(DISPLAY_SETTINGS), "DisplaySettings reactivation failed")
        time.sleep(PLUGIN_INIT_WAIT)

        restarted_expected = capture_edid_baseline()
        check(
            restarted_expected == expected,
            "The supplied EDID fixture changed across reactivation",
        )
        read_edid(expected)
        raise Unavailable(
            "Controller operations and post-restart EDID succeeded, but AIDL trace "
            "is required to prove listener unregister, close, cache release, and reopen"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(
            f"TCID10_LifecycleTeardownAndReinitialization Skipped: {exc}"
        )
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID10_LifecycleTeardownAndReinitialization Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing(
            "TCID10_LifecycleTeardownAndReinitialization Passed", elapsed_time
        )
    )
    return True
