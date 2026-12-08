"""Compare readEDID with the exact EDID bytes supplied to RAFT."""

import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    capture_edid_baseline,
    read_edid,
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
    log_info("Sending the supplied hotplug and EDID YAML files unchanged")
    try:
        expected = capture_edid_baseline()
        actual = read_edid(expected)
        log_info(f"Verified all {len(actual)} supplied EDID bytes")
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID03_ReadSuppliedEdid Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID03_ReadSuppliedEdid Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(log_with_timing("TCID03_ReadSuppliedEdid Passed", elapsed_time))
    return True
