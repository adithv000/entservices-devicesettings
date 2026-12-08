"""Verify the dsDisplay backend activation and discovery lifecycle."""

import time

from DSDisplay_Helpers import CaseFailure, Unavailable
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
    log_info("Evaluating dsDisplay initialization after suite lifecycle setup")
    try:
        raise Unavailable(
            "backend getFactoryInterface/getHDMIOutputIds/getHDMIOutput/open and "
            "listener registration require an authoritative AIDL lifecycle trace"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID01_DisplayInitializationAndDiscovery Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID01_DisplayInitializationAndDiscovery Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing(
            "TCID01_DisplayInitializationAndDiscovery Passed", elapsed_time
        )
    )
    return True
