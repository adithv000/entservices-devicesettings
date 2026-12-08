"""Exercise the parsed EDID path used by isConnectedDeviceRepeater."""

import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    capture_edid_baseline,
    repeater,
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
    log_info("Querying repeater state from the supplied sink EDID")
    try:
        capture_edid_baseline()
        response = repeater()
        log_info(f"Repeater response: {response}")
        raise Unavailable(
            "a false HdcpRepeater value can also be returned after GetDisplayEdid "
            "fails; an AIDL parse-success trace is required to certify this case"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID05_ConnectedDeviceRepeaterQuery Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID05_ConnectedDeviceRepeaterQuery Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing("TCID05_ConnectedDeviceRepeaterQuery Passed", elapsed_time)
    )
    return True
