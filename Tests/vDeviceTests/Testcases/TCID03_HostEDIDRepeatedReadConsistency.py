"""Verify repeated reads retain the approved DSDisplay EDID without reinjection."""

import time

from DSHost_Helpers import CaseFailure, establish_approved_edid, read_host_edid
from DSHost_Utils import PORT0_HOTPLUG_YAML, send_vcomponent_command, log_error, log_info, log_success, log_with_timing


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID03_HostEDIDRepeatedReadConsistency")
    try:
        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        expected = establish_approved_edid()
        for read_number in range(1, 4):
            actual = read_host_edid()
            if actual != expected:
                raise CaseFailure(
                    f"repeat read {read_number} differs from the approved EDID"
                )
            log_info(f"Repeat read {read_number} matched {len(expected)} bytes")
    except CaseFailure as exc:
        log_error(f"TCID03_HostEDIDRepeatedReadConsistency Failed: {exc}")
        return False
    log_success(log_with_timing(
        "TCID03_HostEDIDRepeatedReadConsistency Passed",
        time.perf_counter() - start_time,
    ))
    return True
