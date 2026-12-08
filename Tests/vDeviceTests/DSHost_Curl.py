"""JSON-RPC request builders for APIs backed by DSHost."""

import json

from DSHost_Utils import WPEFRAMEWORK_JSONRPC_URL


DISPLAY_SETTINGS = "org.rdk.DisplaySettings.1"
DEVICE_INFO = "DeviceInfo.1"


def _request(method, params=None, timeout=8, request_id=42):
    payload = {"jsonrpc": "2.0", "id": request_id, "method": method}
    if params is not None:
        payload["params"] = params
    return [
        "curl",
        "-sS",
        "--max-time",
        str(timeout),
        "--header",
        "Content-Type: application/json",
        "--request",
        "POST",
        "--data",
        json.dumps(payload),
        WPEFRAMEWORK_JSONRPC_URL,
    ]


def raw_display_settings(method, params=None, timeout=8, request_id=42):
    qualified = method if method.startswith("org.rdk.") else f"{DISPLAY_SETTINGS}.{method}"
    return _request(qualified, params, timeout, request_id)


def read_host_edid(request_id=42):
    return raw_display_settings("readHostEDID", request_id=request_id)


def get_supported_ms12_config(request_id=42):
    return raw_display_settings("getSupportedMS12Config", request_id=request_id)


def get_device_info_host_edid(request_id=42):
    return _request(f"{DEVICE_INFO}.hostedid", request_id=request_id)
