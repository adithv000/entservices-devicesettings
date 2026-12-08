dsDisplay L3 vDevice Test Suite Framework
=========================================

This directory contains the dsDisplay L3 test framework. Its structure and
per-test plugin lifecycle follow the HDMI-In vDeviceTests suite.

The suite contains TCID01 through TCID30 for dsDisplay lifecycle, RAFT-backed
sink connection and EDID, aspect ratio, repeater, HDCP, AVI, event delivery,
invalid-request handling, and EDID boundary/recovery workflows.
Cases requiring AIDL trace or externally controlled GAME/VIDEO state report
SKIPPED when that evidence is unavailable rather than claiming a false pass.

LAYOUT
------
SuiteManager.py             Test discovery, lifecycle, execution, and summary
DSDisplay_Curl.py           DisplaySettings JSON-RPC request builders
DSDisplay_Helpers.py        Shared JSON-RPC response parsing
DSDisplay_Fixtures.py       Deterministic EDID fixtures
utils.py                    Transport, logging, timing, and plugin lifecycle
Testcases/                  Test modules exposing run_test()
vcomponent_configurations/ Supplied HDMI Output RAFT YAML commands

USAGE
-----
Run from this directory:

  python SuiteManager.py --list
  python SuiteManager.py dsdisplay
  python SuiteManager.py dsdisplay --test TCID03_ReadSuppliedEdid
  python SuiteManager.py -t dsdisplay

The default per-test lifecycle activates org.rdk.DeviceSettings followed by
org.rdk.DisplaySettings, executes the selected test, and deactivates both in
reverse order. Set AUTO_ACTIVATE_PLUGINS=0 only when another process manages
the plugin lifecycle.

CONFIGURATION
-------------
TARGET_HOST                    Target host (default: 127.0.0.1)
JSONRPC_PORT                   Thunder JSON-RPC port (default: 9998)
WPEFRAMEWORK_JSONRPC_URL       Full endpoint override
DSDISPLAY_PLUGIN_INIT_WAIT     Wait after activation in seconds (default: 6)
DSDISPLAY_JSONRPC_TIMEOUT      JSON-RPC curl timeout in seconds (default: 20)
DSDISPLAY_CONTROLLER_REQUEST_TIMEOUT
                               Controller request timeout (default: 30)
DSDISPLAY_TRANSPORT_TIMEOUT    Python transport timeout in seconds (default: 45)
HDMIOUT_VCOMPONENT_API_URL     Full RAFT endpoint override
HDMIOUT_VCOMPONENT_PORT        RAFT port (default: 8083)
DSDISPLAY_EVENT_TIMEOUT        Event/readback timeout in seconds (default: 8)
DSDISPLAY_EDID_TIMEOUT         EDID delivery/readback timeout (default: 20)
DSDISPLAY_DEVICE_OPTIMIZE_STATE
                               Confirmed external mode for TCID08/09

HDMI OUTPUT vCOMPONENT
----------------------
send_vcomponent_command posts only one of the four supplied YAML fixtures,
unchanged. Use send_vcomponent_payload for a testcase-specific variant; it
generates YAML for an approved HDMI Output command and posts it through the same
RAFT endpoint without modifying the supplied fixtures. Integer arrays are
encoded as hexadecimal bytes, and data_hex_chunks is emitted in short rows.

ADDING TEST CASES
-----------------
1. Add Testcases/TCIDxx_<ScenarioName>.py with a callable run_test().
2. Return True to pass, utils.SKIPPED to skip, or False to fail.
3. Register the module name in SUITES["dsdisplay"]["tests"] in SuiteManager.py.
4. Add reusable request builders and response parsers to DSDisplay_Curl.py and
   DSDisplay_Helpers.py instead of duplicating protocol logic in test modules.
