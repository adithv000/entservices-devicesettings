"""Verify DSHost-backed calls recover after dependency lifecycle restart."""

import time

from DSHost_Helpers import (
    CaseFailure,
    establish_approved_edid,
    read_host_edid,
    read_ms12_config,
)
from DSHost_Utils import (
    PORT0_HOTPLUG_YAML,
    send_vcomponent_command,
    PLUGIN_INIT_WAIT,
    activate_plugin,
    deactivate_plugin,
    log_error,
    log_info,
    log_success,
    log_with_timing,
)


def _require_lifecycle(operation, callsign, succeeded):
    if not succeeded:
        raise CaseFailure(f"Controller {operation} failed for {callsign}")


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID06_DeinitializationAndReinitialization")
    try:
        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        expected = establish_approved_edid()
        read_ms12_config()

        _require_lifecycle(
            "deactivate",
            "org.rdk.DisplaySettings",
            deactivate_plugin("org.rdk.DisplaySettings"),
        )
        _require_lifecycle(
            "deactivate",
            "org.rdk.DeviceSettings",
            deactivate_plugin("org.rdk.DeviceSettings"),
        )
        _require_lifecycle(
            "activate",
            "org.rdk.DeviceSettings",
            activate_plugin("org.rdk.DeviceSettings"),
        )
        time.sleep(PLUGIN_INIT_WAIT)
        _require_lifecycle(
            "activate",
            "org.rdk.DisplaySettings",
            activate_plugin("org.rdk.DisplaySettings"),
        )
        time.sleep(PLUGIN_INIT_WAIT)

        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        recovered = establish_approved_edid()
        if recovered != expected or read_host_edid() != expected:
            raise CaseFailure("EDID did not recover after lifecycle restart")
        read_ms12_config()
    except CaseFailure as exc:
        log_error(f"TCID06_DeinitializationAndReinitialization Failed: {exc}")
        return False
    log_success(log_with_timing(
        "TCID06_DeinitializationAndReinitialization Passed",
        time.perf_counter() - start_time,
    ))
    return True
