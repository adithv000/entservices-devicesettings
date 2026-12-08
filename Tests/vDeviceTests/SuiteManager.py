"""
/**
 * @file SuiteManager.py
 * @brief Unified runner for the devicesettings L3 vDevice suites.
 *
 * @testcase SuiteManager
 * @details Runs the hierarchy
 *            devicesettings
 *              |- hdmiin     (AV Input / HDMI IN, utils.py)
 *              |- dsdisplay  (DisplaySettings, DSDisplay_Utils.py)
 *              `- dshost     (DS Host, DSHost_Utils.py)
 *          All test modules live in Testcases/. Each component keeps its own
 *          support module and plugin lifecycle.
 *
 * @precondition
 *  - WPEFramework is running and reachable at the configured JSON-RPC endpoint.
 *  - The plugins listed for each component are available for activation.
 *
 * @pass_criteria
 *  - Each selected test case returns a passing result and is reported as PASSED.
 *
 * @failure_criteria
 *  - Any selected test case fails, raises an exception, or a plugin fails to activate.
 */
"""

import argparse
import importlib
import io
import os
from pathlib import Path
import sys
import time
import traceback


BASE_DIR = Path(__file__).resolve().parent
TESTCASES_DIR = BASE_DIR / "Testcases"

SUITES = {
    "devicesettings": {
        "components": {
            "hdmiin": {
                "label": "HDMI IN",
                "banner": "******************** L3 SUITE - RDK - AV INPUT (HDMI IN) **********************",
                "utils_module": "utils",
                "timing_env_var": "AVINPUT_TIMING_ENABLED",
                "prerequisite_callsigns": ["org.rdk.DeviceSettings"],
                "plugin_callsigns": ["org.rdk.AVInput"],
                "plugin_wait_seconds": 6,
                "init_module": "Init_AVInput_Populate",
                "inter_test_delay_seconds": 1,
                # Legacy HDMI IN behaviour: any truthy return value counts as a pass.
                "pass_if_truthy": True,
                "tests": [
                    # Functional API coverage
                    "TCID01_NumberOfInputs",
                    "TCID02_GetInputDevices",
                    "TCID03_StartStopInput",
                    "TCID04_EdidVersionRoundTrip",
                    "TCID05_ReadWriteEdid",
                    "TCID06_Edid2AllmSupport",
                    "TCID07_GameFeatureAllmStatus",
                    "TCID08_HdmiVersion",
                    "TCID09_SetVideoRectangle",
                    "TCID10_InvalidParameterHandling",
                    # Scenario / multi-step user journeys
                    "TCID11_PortEnumerationConsistency",
                    "TCID12_InputSwitchingLifecycle",
                    "TCID13_EdidProvisioningWorkflow",
                    "TCID14_GameModeProvisioning",
                    "TCID15_VrrProvisioning",
                    "TCID16_MultiPortIndependence",
                    "TCID17_PresentationWindowWorkflow",
                    "TCID18_SourceInspectionWorkflow",
                    "TCID19_AudioMixingWorkflow",
                    "TCID20_NegativeAndBoundaryHandling",
                    "TCID21_DisconnectedPortBehaviour",
                    "TCID22_AidlEventCoverage",
                    # vComponent YAML-driven state injection + JSON-RPC verification
                    "TCID23_ConnectionStatusUpdate",
                    "TCID24_VideoFormatChange",
                    "TCID25_VrrStatusUpdate",
                    "TCID26_SpdInfoFrameReadback",
                    "TCID27_StableSignalState",
                    "TCID28_NoSigToStableSignalTransition",
                    "TCID29_InvalidPortStartStopInput",
                    "TCID30_AviInfoFrameNotification",
                ],
            },
            "dsdisplay": {
                "label": "dsDisplay",
                "banner": "******************** L3 SUITE - RDK - DS DISPLAY ********************",
                "utils_module": "DSDisplay_Utils",
                "timing_env_var": "DSDISPLAY_TIMING_ENABLED",
                "prerequisite_callsigns": ["org.rdk.DeviceSettings"],
                "plugin_callsigns": ["org.rdk.DisplaySettings"],
                # None: use PLUGIN_INIT_WAIT from the component's utils module.
                "plugin_wait_seconds": None,
                "init_module": None,
                "inter_test_delay_seconds": 0,
                "pass_if_truthy": False,
                "tests": [
                    "TCID01_DisplayInitializationAndDiscovery",
                    "TCID02_ConnectedSinkNotification",
                    "TCID03_ReadSuppliedEdid",
                    "TCID04_RepeatedEdidReadConsistency",
                    "TCID05_ConnectedDeviceRepeaterQuery",
                    "TCID06_DisplayAspectRatio",
                    "TCID07_HdcpAuthenticatedCallback",
                    "TCID08_GameModeAviConfiguration",
                    "TCID09_VideoModeAviConfiguration",
                    "TCID10_LifecycleTeardownAndReinitialization",
                    "TCID11_DefaultDisplaySelection",
                    "TCID12_EdidReplacementWorkflow",
                    "TCID13_DisconnectedDisplayBehaviour",
                    "TCID14_DelayedEdidArrival",
                    "TCID15_MissingEdidTimeoutAndRecovery",
                    "TCID16_EdidLengthBoundaries",
                    "TCID17_InvalidEdidDataAndRecovery",
                    "TCID18_GameVideoRoundTripWorkflow",
                    "TCID19_UnchangedAviSettingsAvoidRedundantWrites",
                    "TCID20_AidlEventCoverage",
                    "TCID21_ConnectionStatusUpdate",
                    "TCID22_StopStartPreservesCachedEdid",
                    "TCID23_HdcpStatusUpdate",
                    "TCID24_FrameRateChangedCallback",
                    "TCID25_EventUnregisterAndReregister",
                    "TCID26_InvalidVideoDisplayAndRecovery",
                    "TCID27_IncorrectParameterTypes",
                    "TCID28_RejectedRequestsDoNotEmitEvents",
                    "TCID29_FailedAviSetterPreservesState",
                    "TCID30_InvalidEventRegistration",
                ],
            },
            "dshost": {
                "label": "dsHost",
                "banner": "******************** L3 SUITE - RDK - DS HOST **********************",
                "utils_module": "DSHost_Utils",
                "timing_env_var": "DSHOST_TIMING_ENABLED",
                "prerequisite_callsigns": ["org.rdk.DeviceSettings"],
                "plugin_callsigns": ["org.rdk.DisplaySettings"],
                "plugin_wait_seconds": None,
                "init_module": "Init_DSHost_Populate",
                "inter_test_delay_seconds": 0,
                "pass_if_truthy": False,
                "tests": [
                    "TCID01_HostInitializationAndReachability",
                    "TCID02_STBHostEDIDNotificationRead",
                    "TCID03_HostEDIDRepeatedReadConsistency",
                    "TCID04_DeprecatedDeviceInfoHostEDIDParity",
                    "TCID05_MS12ConfigType",
                    "TCID06_DeinitializationAndReinitialization",
                ],
            },
        },
    },
}


def normalize_name(raw_name):
    return raw_name.strip().replace("_", "").replace("-", "").lower()


def find_name(candidates, requested, kind):
    matches = [name for name in candidates if normalize_name(name) == normalize_name(requested)]
    if not matches:
        raise ValueError(f"Unknown {kind} '{requested}'. Available {kind}s: {list(candidates)}")
    return matches[0]


def select_components(suite_arg, component_arg):
    components = SUITES["devicesettings"]["components"]
    suite_key = normalize_name(suite_arg)
    if suite_key == "devicesettings":
        if component_arg is None:
            return list(components.values())
        return [components[find_name(list(components), component_arg, "component")]]
    if component_arg is None and suite_key in {normalize_name(name) for name in components}:
        return [components[find_name(list(components), suite_arg, "component")]]
    raise ValueError(f"Unknown suite '{suite_arg}'. Available: devicesettings, {list(components)}")


def component_utils(component):
    return importlib.import_module(component["utils_module"])


def resolve_selected_tests(component, requested_tests):
    available = component["tests"]
    if not requested_tests:
        return list(available)
    return [find_name(available, requested, "test") for requested in requested_tests]


def load_test_cases(component, selected_tests):
    if str(TESTCASES_DIR) not in sys.path:
        sys.path.insert(0, str(TESTCASES_DIR))

    cases = []
    for module_name in resolve_selected_tests(component, selected_tests):
        module = importlib.import_module(module_name)
        run_test = getattr(module, "run_test", None)
        if not callable(run_test):
            raise AttributeError(
                f"{getattr(module, '__file__', module_name)} does not expose callable run_test()"
            )
        cases.append((
            module_name,
            run_test,
            getattr(module, "SETUP_REQUIRED", True) is True,
            list(getattr(module, "ADDITIONAL_CALLSIGNS", [])),
        ))
    return cases


def run_component_init(utils, component):
    module_name = component["init_module"]
    if not module_name:
        return True

    utils.log_info(f"Running suite initialization: {module_name}.run_test()")
    try:
        module = importlib.import_module(module_name)
        run_test = getattr(module, "run_test", None)
        if not callable(run_test):
            utils.log_error(f"Init module missing run_test(): {module_name}")
            return False
        initialized = bool(run_test())
    except Exception:
        utils.log_error(f"Suite initialization failed:\n{traceback.format_exc()}")
        return False

    if initialized:
        utils.log_success("Suite initialization completed successfully")
    else:
        utils.log_error("Suite initialization failed")
    return initialized


def activate_component_plugins(utils, component, additional_callsigns):
    callsigns = list(component["prerequisite_callsigns"]) + list(component["plugin_callsigns"])
    callsigns += [name for name in additional_callsigns if name not in callsigns]
    wait_seconds = component["plugin_wait_seconds"]
    if wait_seconds is None:
        wait_seconds = utils.PLUGIN_INIT_WAIT

    activated = []
    for callsign in callsigns:
        utils.log_info(f"Auto-activating '{callsign}' at {utils.WPEFRAMEWORK_JSONRPC_URL}")
        if not utils.activate_plugin(callsign):
            utils.log_error(f"Plugin activation failed: {callsign}")
            return False, activated
        activated.append(callsign)
        utils.log_success(f"Plugin activated: {callsign}")
        time.sleep(wait_seconds)
    return True, activated


def deactivate_component_plugins(utils, callsigns):
    success = True
    for callsign in reversed(callsigns):
        utils.log_info(f"Auto-deactivating '{callsign}'")
        if utils.deactivate_plugin(callsign):
            utils.log_success(f"Plugin deactivated: {callsign}")
        else:
            utils.log_error(f"Plugin deactivation failed: {callsign}")
            success = False
    return success


def run_component(component, selected_tests, auto_activate):
    utils = component_utils(component)
    cases = load_test_cases(component, selected_tests)
    print(component["banner"])
    utils.log_info(f"Auto plugin activation: {'enabled' if auto_activate else 'disabled'}")
    utils.log_info(f"Selected tests: {len(cases)}")

    skipped_value = getattr(utils, "SKIPPED", None)
    passed = failed = skipped = 0
    failed_cases = []
    skipped_cases = []

    for case_name, run_test, setup_required, additional_callsigns in cases:
        utils.log_info(f"\n{'=' * 60}\nRunning: {case_name}\n{'=' * 60}")
        captured = io.StringIO()
        original_stdout = sys.stdout
        sys.stdout = captured
        activated = []
        result = False
        try:
            if not setup_required:
                result = run_test()
            else:
                ready = True
                if auto_activate:
                    ready, activated = activate_component_plugins(
                        utils, component, additional_callsigns
                    )
                if not ready:
                    utils.log_error("Test setup failed because plugin activation did not complete")
                elif not run_component_init(utils, component):
                    utils.log_error("Test setup failed because initialization did not complete")
                else:
                    result = run_test()
        except Exception:
            utils.log_error(f"EXCEPTION in {case_name}:\n{traceback.format_exc()}")
        finally:
            try:
                if activated and not deactivate_component_plugins(utils, activated):
                    result = False
            finally:
                sys.stdout = original_stdout

        print(captured.getvalue(), end="")
        if skipped_value is not None and result == skipped_value:
            skipped += 1
            skipped_cases.append(case_name)
            utils.log_warning(f"[SKIP] {case_name}")
        elif (result if component["pass_if_truthy"] else result is True):
            passed += 1
            utils.log_success(f"[PASS] {case_name}")
        else:
            failed += 1
            failed_cases.append(case_name)
            utils.log_error(f"[FAIL] {case_name}")

        if component["inter_test_delay_seconds"]:
            time.sleep(component["inter_test_delay_seconds"])

    utils.log_info(f"\n{'=' * 60}")
    utils.log_info(f"Suite Summary: {passed} passed, {failed} failed, {skipped} skipped")
    if skipped_cases:
        utils.log_warning(f"Skipped cases: {skipped_cases}")
    if failed_cases:
        utils.log_error(f"Failed cases: {failed_cases}")
    utils.log_info(f"{'=' * 60}")
    return failed == 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Run the devicesettings L3 suites: hdmiin, dsdisplay, dshost"
    )
    parser.add_argument(
        "suite",
        nargs="?",
        default="devicesettings",
        help="devicesettings, or a component name (hdmiin, dsdisplay, dshost)",
    )
    parser.add_argument(
        "component",
        nargs="?",
        help="Optional component when suite is devicesettings",
    )
    parser.add_argument("-t", "--timing", action="store_true", help="Enable timing output for passed test cases")
    parser.add_argument(
        "--test",
        dest="tests",
        action="append",
        help="Run or list a testcase; requires a single component",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List registered tests without running them",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 1

    try:
        selected = select_components(args.suite, args.component)
        if args.tests and len(selected) > 1:
            raise ValueError("--test requires a single component (hdmiin, dsdisplay, or dshost)")

        if args.list:
            for component in selected:
                for test_name in resolve_selected_tests(component, args.tests):
                    print(test_name)
            return 0

        # Timing env vars are read when each component's utils module is imported,
        # which happens inside run_component(), so setting them here is early enough.
        if args.timing:
            for component in selected:
                os.environ[component["timing_env_var"]] = "1"

        auto_activate = os.environ.get("AUTO_ACTIVATE_PLUGINS", "1").lower() not in (
            "0",
            "false",
            "no",
        )
        results = []
        for component in selected:
            print(f"\n=== devicesettings > {component['label']} ===", flush=True)
            results.append((component["label"], run_component(component, args.tests, auto_activate)))
    except (AttributeError, ImportError, OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    failed_components = [label for label, ok in results if not ok]
    if failed_components:
        print(f"ERROR: Failed components: {failed_components}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
