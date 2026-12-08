"""Verify that the DSHost-backed JSON-RPC path is reachable."""

from DSHost_Helpers import CaseFailure, read_ms12_config
from DSHost_Utils import log_error, log_info


def run_test():
    try:
        config = read_ms12_config()
    except CaseFailure as exc:
        log_error(f"DSHost reachability probe failed: {exc}")
        return False
    log_info(f"DSHost-backed MS12 configuration is reachable: {config}")
    return True
