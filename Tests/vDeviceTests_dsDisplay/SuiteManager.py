"""Run the dsDisplay L3 vDevice test suite."""

import argparse
import importlib
import io
import os
from pathlib import Path
import sys
import time

from utils import (
    PLUGIN_INIT_WAIT,
    SKIPPED,
    WPEFRAMEWORK_JSONRPC_URL,
    activate_plugin,
    deactivate_plugin,
    log_error,
    log_info,
    log_success,
    log_warning,
)


BASE_DIR = Path(__file__).resolve().parent
SUITES = {
    "dsdisplay": {
        "banner": "******************** L3 SUITE - RDK - DS DISPLAY ********************",
        "module_dir": BASE_DIR / "Testcases",
        "prerequisite_callsigns": ["org.rdk.DeviceSettings"],
        "plugin_callsigns": ["org.rdk.DisplaySettings"],
        "lifecycle": "per_test",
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
}


def normalize_name(raw_name):
    return raw_name.strip().replace("_", "").replace("-", "").lower()


def resolve_selected_tests(suite_name, requested_tests):
    available_tests = SUITES[suite_name]["tests"]
    if not requested_tests:
        return list(available_tests)

    resolved = []
    for requested in requested_tests:
        matches = [
            name
            for name in available_tests
            if normalize_name(name) == normalize_name(requested)
        ]
        if not matches:
            raise ValueError(
                f"Unknown test '{requested}'. Available tests: {available_tests}"
            )
        resolved.extend(matches)
    return resolved


def load_test_cases(suite_name, selected_tests=None):
    suite = SUITES[suite_name]
    module_dir = str(suite["module_dir"])
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    test_cases = []
    for module_name in resolve_selected_tests(suite_name, selected_tests):
        module = importlib.import_module(module_name)
        run_test = getattr(module, "run_test", None)
        if not callable(run_test):
            raise AttributeError(
                f"{getattr(module, '__file__', module_name)} "
                "does not expose callable run_test()"
            )
        test_cases.append((module_name, run_test))
    return suite["banner"], test_cases


def activate_test_plugins(suite_name):
    suite = SUITES[suite_name]
    callsigns = suite["prerequisite_callsigns"] + suite["plugin_callsigns"]
    activated = []

    for callsign in callsigns:
        log_info(
            f"Auto-activating '{callsign}' via JSON-RPC at "
            f"{WPEFRAMEWORK_JSONRPC_URL}"
        )
        if not activate_plugin(callsign):
            log_error(f"Plugin activation failed: {callsign}")
            return False, activated
        activated.append(callsign)
        log_success(f"Plugin activated: {callsign}")
        time.sleep(PLUGIN_INIT_WAIT)

    return True, activated


def deactivate_test_plugins(callsigns):
    success = True
    for callsign in reversed(callsigns):
        log_info(f"Auto-deactivating '{callsign}'")
        if deactivate_plugin(callsign):
            log_success(f"Plugin deactivated: {callsign}")
        else:
            log_error(f"Plugin deactivation failed: {callsign}")
            success = False
    return success


def run_suite(suite_name, selected_tests=None):
    suite = SUITES[suite_name]
    if suite.get("lifecycle") != "per_test":
        raise ValueError(f"Unsupported lifecycle '{suite.get('lifecycle')}'")

    banner, test_cases = load_test_cases(suite_name, selected_tests)
    print(banner)
    auto_activate = os.environ.get("AUTO_ACTIVATE_PLUGINS", "1").lower() not in (
        "0",
        "false",
        "no",
    )
    log_info(f"Plugin lifecycle: {suite['lifecycle']}")
    log_info(f"Auto plugin activation: {'enabled' if auto_activate else 'disabled'}")
    log_info(f"Selected tests: {len(test_cases)}")

    passed = failed = skipped = 0
    failed_cases = []
    skipped_cases = []

    for test_name, run_test in test_cases:
        log_info(f"\n{'=' * 60}\nRunning: {test_name}\n{'=' * 60}")
        captured = io.StringIO()
        original_stdout = sys.stdout
        sys.stdout = captured
        activated = []
        result = False

        try:
            ready = True
            if auto_activate:
                ready, activated = activate_test_plugins(suite_name)
            if ready:
                result = run_test()
            else:
                log_error("Test setup failed because plugin activation did not complete")
        except Exception as exc:
            log_error(f"EXCEPTION in {test_name}: {exc}")
        finally:
            try:
                if auto_activate and not deactivate_test_plugins(activated):
                    result = False
            finally:
                sys.stdout = original_stdout

        print(captured.getvalue(), end="")
        if result == SKIPPED:
            skipped += 1
            skipped_cases.append(test_name)
            log_warning(f"[SKIP] {test_name}")
        elif result is True:
            passed += 1
            log_success(f"[PASS] {test_name}")
        else:
            failed += 1
            failed_cases.append(test_name)
            log_error(f"[FAIL] {test_name}")

    log_info(f"\n{'=' * 60}")
    log_info(f"Suite Summary: {passed} passed, {failed} failed, {skipped} skipped")
    if skipped_cases:
        log_warning(f"Skipped cases: {skipped_cases}")
    if failed_cases:
        log_error(f"Failed cases: {failed_cases}")
    log_info(f"{'=' * 60}")
    return failed == 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run dsDisplay L3 test suites")
    parser.add_argument("suite", nargs="?", default="dsdisplay")
    parser.add_argument("-t", "--timing", action="store_true")
    parser.add_argument("--test", dest="tests", action="append")
    parser.add_argument(
        "--list",
        action="store_true",
        help="List registered tests without activating plugins",
    )
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 0 if exc.code == 0 else 1

    matches = [
        name for name in SUITES if normalize_name(name) == normalize_name(args.suite)
    ]
    if not matches:
        log_error(f"Unknown suite '{args.suite}'. Available: {list(SUITES)}")
        return 1
    suite_name = matches[0]

    if args.list:
        for test_name in resolve_selected_tests(suite_name, args.tests):
            print(test_name)
        return 0
    if args.timing:
        os.environ["DSDISPLAY_TIMING_ENABLED"] = "1"

    try:
        return 0 if run_suite(suite_name, args.tests) else 1
    except (AttributeError, ImportError, OSError, ValueError) as exc:
        log_error(str(exc))
        return 1


if __name__ == "__main__":
    sys.exit(main())
