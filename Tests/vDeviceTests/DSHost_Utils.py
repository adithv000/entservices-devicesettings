"""Transport, lifecycle, logging and result utilities for DSHost L3 tests."""

import json
import os
from pathlib import Path
import subprocess
import time


SKIPPED = "SKIPPED"
TARGET_HOST = os.environ.get("TARGET_HOST", "127.0.0.1")
WPEFRAMEWORK_JSONRPC_URL = (
    os.environ.get("WPEFRAMEWORK_JSONRPC_URL")
    or os.environ.get("JSONRPC_URL")
    or f"http://{TARGET_HOST}:{os.environ.get('JSONRPC_PORT', '9998')}/jsonrpc"
)
PLUGIN_INIT_WAIT = float(
    os.environ.get("DSHOST_PLUGIN_INIT_WAIT", os.environ.get("PLUGIN_INIT_WAIT", "6"))
)
if PLUGIN_INIT_WAIT < 0:
    raise ValueError("Plugin initialization wait must be non-negative")
EVENT_TIMEOUT = float(os.environ.get("DSHOST_EVENT_TIMEOUT", "8"))
if EVENT_TIMEOUT <= 0:
    raise ValueError("DSHost event timeout must be positive")

BASE_DIR = Path(__file__).resolve().parent
PORT0_HOTPLUG_YAML = BASE_DIR / "vcomponent_configurations" / "dshost" / "commands" / "hdmioutput_hotplug_state.yaml"

def _default_edid_config():
    candidates = [
        BASE_DIR
        / "vcomponent_configurations"
        / "dshost"
        / "commands"
        / "hdmioutput_edid_read.yaml",
        BASE_DIR
        / "vcomponent_configurations"
        / "dsdisplay"
        / "commands"
        / "hdmioutput_edid_read.yaml",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    return str(candidates[0])


DSHOST_EDID_CONFIG = os.environ.get(
    "DSHOST_EDID_CONFIG", _default_edid_config()
)
HDMIOUT_VCOMPONENT_API_URL = os.environ.get(
    "HDMIOUT_VCOMPONENT_API_URL"
) or f"http://{TARGET_HOST}:{os.environ.get('HDMIOUT_VCOMPONENT_PORT', '8083')}/api/postKVP"

RESET = "\033[0m"
BOLD = "\033[1m"
RED = "\033[91m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
CYAN = "\033[96m"


def log_info(message):
    print(f"{CYAN}{message}{RESET}", flush=True)


def log_success(message):
    print(f"{GREEN}{BOLD}{message}{RESET}", flush=True)


def log_warning(message):
    print(f"{YELLOW}{message}{RESET}", flush=True)


def log_error(message):
    print(f"{RED}{BOLD}{message}{RESET}", flush=True)


def log_with_timing(message, elapsed_time):
    if os.environ.get("DSHOST_TIMING_ENABLED"):
        return f"{message} time consumed: {elapsed_time:.3f}s"
    return message


def send_curl_command(command):
    try:
        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
            timeout=float(os.environ.get("DSHOST_TRANSPORT_TIMEOUT", "15")),
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        log_error(f"JSON-RPC transport failed: {exc}")
        return ""
    if completed.returncode:
        log_error(f"JSON-RPC curl failed ({completed.returncode}): {completed.stderr.strip()}")
        return ""
    response = completed.stdout.strip()
    try:
        json.loads(response)
    except (TypeError, ValueError):
        log_error(f"JSON-RPC returned empty or malformed JSON: {response[:200]!r}")
        return ""
    return response


def send_vcomponent_command(path):
    command = [
        "curl",
        "-sS",
        "--max-time",
        "8",
        "-w",
        "\n%{http_code}",
        "-X",
        "POST",
        "-H",
        "Content-Type: application/x-yaml",
        "--data-binary",
        f"@{path}",
        HDMIOUT_VCOMPONENT_API_URL,
    ]
    try:
        completed = subprocess.run(
            command, capture_output=True, text=True, check=False, timeout=10
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        log_error(f"HDMI Output transport failed: {exc}")
        return False, str(exc)

    body, separator, status_text = completed.stdout.rpartition("\n")
    if completed.returncode == 52:
        log_warning(
            "HDMI Output closed with curl 52; delivery is unconfirmed and must "
            "be proven by exact JSON-RPC EDID readback"
        )
        return True, completed.stderr.strip()
    if completed.returncode != 0 or not separator:
        detail = (
            f"rc={completed.returncode}, stdout={completed.stdout!r}, "
            f"stderr={completed.stderr!r}"
        )
        log_error(f"HDMI Output transport failed: {detail}")
        return False, detail
    try:
        status = int(status_text.strip())
    except ValueError:
        return False, f"missing HTTP status: {completed.stdout!r}"
    if not 200 <= status < 300:
        return False, f"HTTP {status}: {body}"
    return True, f"HTTP {status}: {body}"


def _controller_request(action, callsign, timeout_seconds=40):
    from DSHost_Curl import _request

    deadline = time.monotonic() + timeout_seconds
    while True:
        response = send_curl_command(
            _request(
                f"Controller.1.{action}",
                {"callsign": callsign},
                timeout=5,
                request_id=1,
            )
        )
        try:
            body = json.loads(response)
        except (TypeError, ValueError):
            body = None
        if isinstance(body, dict) and "result" in body:
            result = body["result"]
            if result is not False and not (
                isinstance(result, dict) and result.get("success") is False
            ):
                return True
        if time.monotonic() + 1 >= deadline:
            log_error(f"Controller {action} failed for {callsign}: {response!r}")
            return False
        time.sleep(1)


def activate_plugin(callsign, timeout_seconds=40):
    return _controller_request("activate", callsign, timeout_seconds)


def deactivate_plugin(callsign, timeout_seconds=40):
    return _controller_request("deactivate", callsign, timeout_seconds)
