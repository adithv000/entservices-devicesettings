"""JSON-RPC curl command builders for the DS Display L3 suite."""

import json

from DSDisplay_Utils import JSONRPC_REQUEST_TIMEOUT, WPEFRAMEWORK_JSONRPC_URL

DISPLAY = "org.rdk.DisplaySettings.1"


def _request(method, params=None, timeout=None, request_id=42):
    timeout = JSONRPC_REQUEST_TIMEOUT if timeout is None else timeout
    payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        payload["params"] = params
    return [
        "curl", "-sS", "--max-time", str(timeout),
        "--header", "Content-Type: application/json",
        "--request", "POST", "--data", json.dumps(payload),
        WPEFRAMEWORK_JSONRPC_URL,
    ]


def raw_display(method, params=None, timeout=None, request_id=42):
    """Build a DisplaySettings request without coercing malformed test parameters."""
    qualified = method if method.startswith("org.rdk.") else f"{DISPLAY}.{method}"
    return _request(qualified, params, timeout, request_id)


def read_edid():
    return raw_display("readEDID")


def repeater():
    return raw_display("isConnectedDeviceRepeater")


def aspect(video_display=None):
    params = None if video_display is None else {"videoDisplay": video_display}
    return raw_display("getDisplayAspectRatio", params)


def register_event(event, listener_id):
    return raw_display("register", {"event": event, "id": listener_id})


def unregister_event(event, listener_id):
    return raw_display("unregister", {"event": event, "id": listener_id})
