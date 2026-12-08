"""Read the approved DSDisplay EDID through the STB DSHost callback path."""

import time

from DSHost_Helpers import CaseFailure, establish_approved_edid
from DSHost_Utils import PORT0_HOTPLUG_YAML, send_vcomponent_command, log_error, log_info, log_success, log_with_timing


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID02_STBHostEDIDNotificationRead")
    try:
        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        expected = establish_approved_edid()
        log_info(f"Verified the approved {len(expected)}-byte EDID through readHostEDID")
    except CaseFailure as exc:
        log_error(f"TCID02_STBHostEDIDNotificationRead Failed: {exc}")
        return False
    log_success(log_with_timing(
        "TCID02_STBHostEDIDNotificationRead Passed",
        time.perf_counter() - start_time,
    ))
    return True
