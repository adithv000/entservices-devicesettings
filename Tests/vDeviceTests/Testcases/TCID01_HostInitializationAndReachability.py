"""Verify that both implemented DSHost branches are operational after setup."""

import time

from DSHost_Helpers import CaseFailure, establish_approved_edid, read_ms12_config
from DSHost_Utils import PORT0_HOTPLUG_YAML, send_vcomponent_command, log_error, log_info, log_success, log_with_timing


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID01_HostInitializationAndReachability")
    try:
        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        expected = establish_approved_edid()
        config = read_ms12_config()
        log_info(
            f"DSHost initialized: {len(expected)}-byte STB EDID path and "
            f"MS12 configuration {config} are reachable"
        )
    except CaseFailure as exc:
        log_error(f"TCID01_HostInitializationAndReachability Failed: {exc}")
        return False

    log_success(log_with_timing(
        "TCID01_HostInitializationAndReachability Passed",
        time.perf_counter() - start_time,
    ))
    return True
