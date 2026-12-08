"""Inject the supplied HDCP authenticated/2.x status into the sink interface."""

import time

from DSDisplay_Helpers import (
    CaseFailure,
    Unavailable,
    aspect,
    capture_edid_baseline,
    hdcp,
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
    log_info("Sending the supplied AUTHENTICATED/VERSION_2_X HDCP YAML")
    try:
        expected = capture_edid_baseline()
        hdcp()
        read_edid(expected)
        aspect(expected=None, video_display="HDMI0")
        raise Unavailable(
            "HDCP has no mapped DisplaySettings JSON notification; an AIDL trace "
            "must prove onHDCPStatusChanged, DS authentication, and version 2.x"
        )
    except (Unavailable, StimulusUnavailable) as exc:
        log_warning(f"TCID07_HdcpAuthenticatedCallback Skipped: {exc}")
        return SKIPPED
    except CaseFailure as exc:
        log_error(f"TCID07_HdcpAuthenticatedCallback Failed: {exc}")
        return False

    elapsed_time = time.perf_counter() - start_time
    log_success(
        log_with_timing("TCID07_HdcpAuthenticatedCallback Passed", elapsed_time)
    )
    return True
