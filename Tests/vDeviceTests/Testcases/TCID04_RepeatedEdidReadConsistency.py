"""Verify repeated readEDID calls return the unchanged supplied sink EDID."""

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
    log_info("Establishing one EDID fixture for repeated reads")
    try:
        expected = capture_edid_baseline()
        reads = [read_edid(expected) for _ in range(3)]
        if not all(value == reads[0] for value in reads[1:]):
            raise CaseFailure("Repeated readEDID responses are not identical")
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID04_RepeatedEdidReadConsistency Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID04_RepeatedEdidReadConsistency Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing(
            "TCID04_RepeatedEdidReadConsistency Passed", elapsed_time
        )
    )
    return True
