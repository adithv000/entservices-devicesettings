devicesettings L3 vDevice Test Suite
====================================

Unified runner for the devicesettings L3 vDevice suites. All 66 test modules
live in Testcases/, and the components form this hierarchy:

  devicesettings
    |- hdmiin      AV Input (HDMI IN) - TCID01-TCID30   (utils.py)
    |- dsdisplay   DisplaySettings    - TCID01-TCID30   (DSDisplay_Utils.py)
    `- dshost      DS Host            - TCID01-TCID06   (DSHost_Utils.py)

Each component keeps its own support module, plugin lifecycle, and timing
behaviour. Test cases are not shared between components.

EXECUTION
---------
Run from this directory (vDeviceTests/):

  python3 SuiteManager.py --list                      # list all components
  python3 SuiteManager.py devicesettings              # all three components
  python3 SuiteManager.py hdmiin                      # one component
  python3 SuiteManager.py dsdisplay
  python3 SuiteManager.py dshost
  python3 SuiteManager.py -t devicesettings           # with timing output

Run a single test (requires a single component):
  python3 SuiteManager.py hdmiin --test TCID03_StartStopInput
  python3 SuiteManager.py dsdisplay --test TCID03_ReadSuppliedEdid
  python3 SuiteManager.py dshost --test TCID02_STBHostEDIDNotificationRead

  python3 SuiteManager.py hdmiin --list               # list one component

Default actions:
Plugin activation and deactivation are done around every testcase by default:
- Controller.1.activate for each component's plugins (see the table below).
- The component's init step runs where one is defined (HDMI IN baseline, DSHost
  reachability probe).
- The testcase runs.
- The plugins are deactivated in reverse order.

Plugins per component:
- hdmiin     : org.rdk.DeviceSettings, org.rdk.AVInput
- dsdisplay  : org.rdk.DeviceSettings, org.rdk.DisplaySettings
- dshost     : org.rdk.DeviceSettings, org.rdk.DisplaySettings
- dshost TCID04 additionally activates DeviceInfo.

Note: Plugin activation timing and the inter-test delay differ per component
(HDMI IN sleeps 6 s after activation and 1 s after each test; dsDisplay and
dsHost use their PLUGIN_INIT_WAIT setting). See the component sections below.

Disable automatic plugin lifecycle management only if needed:
- export AUTO_ACTIVATE_PLUGINS=0

ENDPOINTS / DEFAULTS
--------------------
- MW JSON-RPC        : http://127.0.0.1:9998/jsonrpc
- HDMI vComponent   : http://127.0.0.1:8082/api/postKVP

Useful overrides:
- TARGET_HOST                 (applies to the endpoint)
- JSONRPC_PORT
- WPEFRAMEWORK_JSONRPC_URL     (full URL, highest priority)
- AVINPUT_EVENT_TIMEOUT        (seconds to wait for each notification; default 8)

TCID27 and TCID28 capture JSON-RPC notifications over a persistent WebSocket
implemented with the Python standard library; no pip packages are required.

Examples:

# inside QEMU guest (services on localhost)
python3 SuiteManager.py devicesettings

# from host against QEMU target IP
export TARGET_HOST=127.0.0.1
export JSONRPC_PORT=9998
python3 SuiteManager.py devicesettings
# then forward the port via QEMU:
#   hostfwd=tcp:127.0.0.1:9998-:9998
# and set WPEFramework "binding":"0.0.0.0" in /etc/WPEFramework/config.json.

TEST CASES
----------
TCID01_NumberOfInputs          - numberOfInputs returns a valid port count.
TCID02_GetInputDevices         - getInputDevices lists id/locator/connected.
TCID03_StartStopInput          - startInput/stopInput + onInputStatusChanged.
TCID04_EdidVersionRoundTrip    - set/get EDID version (HDMI2.0 / HDMI1.4).
TCID05_ReadWriteEdid           - readEDID / writeEDID / re-read round-trip.
TCID06_Edid2AllmSupport        - EDID-2.0 gated ALLM-in-EDID set/get.
TCID07_GameFeatureAllmStatus   - getSupportedGameFeatures + getGameFeatureStatus.
TCID08_HdmiVersion             - getHdmiVersion returns capability version.
TCID09_SetVideoRectangle       - setVideoRectangle (full-screen + PIP).
TCID10_InvalidParameterHandling- malformed portId/typeOfInput handled gracefully.

HDMI IN SCENARIO TEST CASES (hdmiin, TCID11-TCID30)
----------------------------------------------
Multi-step user journeys chaining several APIs, with baseline capture and
restore in a finally block so each scenario leaves the device as it found it.

TCID11_PortEnumerationConsistency - numberOfInputs vs getInputDevices cross-check
                                   (count, contiguous ids, locator/id match).
TCID12_InputSwitchingLifecycle    - direct source switching across all ports
                                   without an intervening stop + stop idempotency.
TCID13_EdidProvisioningWorkflow   - readEDID -> setEdidVersion -> writeEDID ->
                                   re-read; validates base64 + 128-byte blocks.
TCID14_GameModeProvisioning       - Game Mode on/off via ALLM-in-EDID, with ALLM
                                   status queried in both states.
TCID15_VrrProvisioning            - VRR advertisement toggled on/off and verified.
TCID16_MultiPortIndependence      - opposing settings on 2 ports; asserts no
                                   cross-contamination between ports.
TCID17_PresentationWindowWorkflow - full-screen -> PIP -> move -> restore -> stop,
                                   plus post-stop geometry call handling.
TCID18_SourceInspectionWorkflow   - one-pass diagnostics report (HDMI version,
                                   SPD, raw SPD, and video mode).
TCID19_AudioMixingWorkflow        - requestAudioMix true/false + mixer level sweep
                                   including both 0/100 extremes.
TCID20_NegativeAndBoundaryHandling- non-numeric + out-of-range portId, unknown
                                   typeOfInput, invalid edidVersion, then health.
TCID21_DisconnectedPortBehaviour  - locks in graceful degradation on a port with
                                   no source (empty video mode, not errors).
TCID22_AidlEventCoverage          - injects connection, signal, VIC, VRR, AVI,
                                   audio, SPD, DRM, VSIF, and HDCP events.
TCID27_StableSignalState          - drives HDMI signal transitions and captures
                                   each onSignalChanged notification.
TCID28_NoSigToStableSignalTransition - captures no-signal, unstable-signal, and
                                      stable-signal notifications in order.
TCID29_InvalidPortStartStopInput  - rejects startInput with invalid portId 10,
                                   then verifies normal stop/start still works.
TCID30_AviInfoFrameNotification  - posts the AVI InfoFrame YAML and captures the
                                   aviContentTypeUpdate notification.

VERIFIED JSON-RPC CONTRACT
--------------------------
Parameter spelling and response shapes in AVInput_Curl.py / AVInput_Helpers.py
were confirmed against a live vDevice run (wpeframework_vdevice.log, 21/21 pass):

  portId          : INTEGER (e.g. 0), not a string
  startInput      : {portId, typeOfInput, requestAudioMix, plane, topMost}
  getInputDevices : returns the same list under BOTH "devices" and "deviceList"
  numberOfInputs  : {"numberOfInputs":2,"success":true}
  readEDID        : {"EDID":"<base64>","success":true}
  getEdidVersion  : {"edidVersion":"HDMI2.0","success":true}
  getEdid2AllmSupport : {"allmSupport":true,"success":true}
  getVRRSupport   : {"vrrSupport":false,"success":true}
  getHdmiVersion  : {"HdmiCapabilityVersion":"2.1","success":true}
  getSPD/getRawSPD: {"HDMISPD":"...","success":true}
  currentVideoMode: {"currentVideoMode":"","success":true}  <- empty w/o a source

Known vDevice behaviours the scenarios accommodate:
  - Both HDMI ports report connected:false (no physical source on the bench).
  - startInput succeeds even on a disconnected port.
  - currentVideoMode is an empty string when no source is attached.
  - getSupportedGameFeatures returns {"supportedGameFeatures":[],"success":false}
    on the vDevice, so scenarios rely on getGameFeatureStatus instead.

NOTE ON ASYNC EVENTS
--------------------
TCID22 posts connection, signal, video format, VRR, and InfoFrame stimuli to
the HDMI Input vComponent. JSON is sent as valid YAML directly to postKVP, so
the test does not depend on local command-template files. Some vComponent
builds apply a command and close the connection without a response; curl error
52 is therefore treated as accepted by the transport helper.

NOTES
-----
- JSON-RPC parameter spelling in AVInput_Curl.py follows the working curl set in
  curl_extract.txt (audioMix / planeType / topMost / portId as string). If a
  target build exposes different parameter spelling, adjust the builders in
  AVInput_Curl.py (single source of truth).

Troubleshooting:
- On "connection refused", verify WPEFramework JSON-RPC is reachable using the
  endpoint overrides above.

DSDISPLAY (dsdisplay, TCID01-TCID30)
====================================
DisplaySettings L3 suite. The suite covers DS lifecycle, RAFT-backed sink
connection and EDID, aspect ratio, repeater, HDCP, AVI, event delivery,
invalid-request handling, and EDID boundary/recovery workflows.
Cases requiring AIDL trace or externally controlled GAME/VIDEO state report
SKIPPED when that evidence is unavailable rather than claiming a false pass.

Support modules (vDeviceTests/):
  DSDisplay_Utils.py          Transport, logging, timing, plugin lifecycle
  DSDisplay_Curl.py           DisplaySettings JSON-RPC request builders
  DSDisplay_Helpers.py        Shared JSON-RPC response parsing
  DSDisplay_Fixtures.py       Deterministic EDID fixtures
  vcomponent_configurations/dsdisplay/commands/
                              Supplied HDMI Output RAFT YAML commands

HDMI OUTPUT vCOMPONENT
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
send_vcomponent_command posts only one of the four supplied YAML fixtures,
unchanged. Use send_vcomponent_payload for a testcase-specific variant; it
generates YAML for an approved HDMI Output command and posts it through the same
RAFT endpoint without modifying the supplied fixtures. Integer arrays are
encoded as hexadecimal bytes, and data_hex_chunks is emitted in short rows.

Adding dsDisplay test cases:
1. Add Testcases/TCIDxx_<ScenarioName>.py with a callable run_test().
2. Return True to pass, utils.SKIPPED to skip, or False to fail.
3. Register the module name in the dsdisplay "tests" list in SuiteManager.py.
4. Put reusable request builders and parsers in DSDisplay_Curl.py and
   DSDisplay_Helpers.py instead of duplicating protocol logic in test modules.

DSHOST (dshost, TCID01-TCID06)
==============================
DSHost L3 suite for the approved STB-profile DSHost scenarios.

Current DSHost COM-RPC surface:
  IDeviceSettingsHost::GetEDID
    -> org.rdk.DisplaySettings.1.readHostEDID
  IDeviceSettingsHost::GetMS12ConfigType
    -> org.rdk.DisplaySettings.1.getSupportedMS12Config

Support modules (vDeviceTests/):
  DSHost_Utils.py             Transport, logging, timing, plugin lifecycle
  DSHost_Curl.py              Central JSON-RPC request builders
  DSHost_Helpers.py           Strict envelope and response parsers
  Init_DSHost_Populate.py     Live reachability probe for implemented cases
  vcomponent_configurations/dshost/commands/
                              DSHost HDMI Output RAFT YAML commands

Configuration:
  TARGET_HOST                    default 127.0.0.1
  JSONRPC_PORT                   default 9998
  WPEFRAMEWORK_JSONRPC_URL       full endpoint override
  DSHOST_PLUGIN_INIT_WAIT        seconds, default 6
  DSHOST_TRANSPORT_TIMEOUT       seconds, default 15
  DSHOST_EVENT_TIMEOUT           EDID readback wait, default 8
  DSHOST_EDID_CONFIG             approved DSDisplay EDID YAML override
  HDMIOUT_VCOMPONENT_API_URL     default http://TARGET_HOST:8083/api/postKVP
  AUTO_ACTIVATE_PLUGINS=0        disable lifecycle management

Suite exit status is nonzero only for setup, test, cleanup, import, or argument
failures. Explicitly unavailable scenarios are listed as skipped and do not
fail a run.

Approved EDID source
The suite does not generate, repair, normalize, or rewrite EDID data. It reads
params.data from the approved hdmioutput_edid_read.yaml and posts an unchanged
bundled copy to the HDMI Output vComponent. The default search checks:

  vcomponent_configurations/dshost/commands/hdmioutput_edid_read.yaml
  vcomponent_configurations/dsdisplay/commands/hdmioutput_edid_read.yaml

DSHOST_EDID_CONFIG may select a deployed copy explicitly. Only its approved
fixed hdmioutput/edid_read schema and port 0 are accepted. A curl 52 empty reply
is treated only as unconfirmed delivery; the testcase must subsequently read
the exact expected bytes through readHostEDID before it can pass.

Test cases
TCID01 Verifies initialization through exact STB EDID callback/readback and
       MS12 configuration reachability.
TCID02 Sends the approved EDID unchanged and verifies exact readHostEDID bytes.
TCID03 Injects once and verifies three additional cached reads are identical.
TCID04 Compares deprecated DeviceInfo.hostedid with DisplaySettings.readHostEDID.
TCID05 Validates CONFIG_Z/CONFIG_X/CONFIG_Y/CONFIG_NONE from persisted MS12 data.
TCID06 Restarts DeviceSettings/DisplaySettings, reinjects the approved EDID, and
       verifies EDID and MS12 recovery.

CPU temperature and chipset ID are not DSHost APIs. Preferred sleep mode and
dsGetVersion are absent from the current DSHost interface and are not tested.

The DeviceInfo Controller callsign is DeviceInfo and the versioned JSON-RPC
route used for deprecated parity coverage is DeviceInfo.1.hostedid.
