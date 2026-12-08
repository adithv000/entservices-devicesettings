"""Verify the persisted DSHost MS12 configuration JSON-RPC mapping."""

import time

from DSHost_Helpers import CaseFailure, read_ms12_config
from DSHost_Utils import log_error, log_info, log_success, log_with_timing


def run_test():
    start_time = time.perf_counter()
    log_info("Running TCID05_MS12ConfigType")
    try:
        config = read_ms12_config()
        log_info(f"Verified supported MS12 configuration: {config}")
    except CaseFailure as exc:
        log_error(f"TCID05_MS12ConfigType Failed: {exc}")
        return False
    log_success(log_with_timing(
        "TCID05_MS12ConfigType Passed",
        time.perf_counter() - start_time,
    ))
    return True
