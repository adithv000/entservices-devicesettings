"""Compare deprecated DeviceInfo.hostedid with the primary DisplaySettings path."""

import time

from DSHost_Helpers import (
    CaseFailure,
    establish_approved_edid,
    read_device_info_host_edid,
    read_host_edid,
)
from DSHost_Utils import PORT0_HOTPLUG_YAML, send_vcomponent_command, log_error, log_info, log_success, log_with_timing


ADDITIONAL_CALLSIGNS = ["DeviceInfo"]


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID04_DeprecatedDeviceInfoHostEDIDParity")
    try:
        send_vcomponent_command(PORT0_HOTPLUG_YAML)
        expected = establish_approved_edid()
        display_edid = read_host_edid(expected_id=42)
        device_info_edid = read_device_info_host_edid(expected_id=43)
        if display_edid != expected:
            raise CaseFailure("DisplaySettings readHostEDID differs from approved EDID")
        if device_info_edid != expected:
            raise CaseFailure("deprecated DeviceInfo.hostedid differs from approved EDID")
        if device_info_edid != display_edid:
            raise CaseFailure("DeviceInfo and DisplaySettings EDID values differ")
    except CaseFailure as exc:
        log_error(f"TCID04_DeprecatedDeviceInfoHostEDIDParity Failed: {exc}")
        return False
    log_success(log_with_timing(
        "TCID04_DeprecatedDeviceInfoHostEDIDParity Passed",
        time.perf_counter() - start_time,
    ))
    return True
