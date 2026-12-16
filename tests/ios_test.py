import os
import time
import traceback
from datetime import datetime

import pytest
from appium import webdriver
from appium.options.ios import XCUITestOptions

from pcloudy_observability import collect_observability


# ============================================================
# CONFIGURATION
# ============================================================

BUNDLE_ID = os.getenv(
    "IOS_BUNDLE_ID",
    "com.saucelabs.mydemo.app.ios"
)

DEVICE_NAME = os.getenv(
    "PCLOUDY_DEVICE_NAME",
    "APPLE_iPhone15_iOS_26.5.0_f5299"
)

IOS_VERSION = os.getenv(
    "PCLOUDY_IOS_VERSION",
    "26.5.0"
)

PCLOUDY_USERNAME = os.environ["PCLOUDY_USERNAME"]
PCLOUDY_API_KEY = os.environ["PCLOUDY_API_KEY"]

PCLOUDY_APP_NAME = os.getenv(
    "PCLOUDY_APP_NAME",
    "MyDemoApp.ipa"
)

PCLOUDY_APPIUM_URL = (
    "https://device.pcloudy.com/appiumcloud/wd/hub"
)

OBSERVABILITY_RESULTS_DIR = os.getenv(
    "PCLOUDY_RESULTS_DIR",
    "performance-results/observability"
)


# ============================================================
# TIME HELPER
# ============================================================

def get_time():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


# ============================================================
# CREATE APPIUM DRIVER
# ============================================================

def create_driver():

    options = XCUITestOptions()

    # Basic iOS capabilities
    options.set_capability("platformName", "iOS")
    options.set_capability("appium:automationName", "XCUITest")
    options.set_capability("appium:deviceName", DEVICE_NAME)
    options.set_capability("appium:platformVersion", IOS_VERSION)
    options.set_capability("appium:bundleId", BUNDLE_ID)
    options.set_capability("appium:noReset", False)
    options.set_capability("appium:newCommandTimeout", 600)

    # pCloudy Authentication
    options.set_capability(
        "pCloudy_Username",
        PCLOUDY_USERNAME
    )

    options.set_capability(
        "pCloudy_ApiKey",
        PCLOUDY_API_KEY
    )

    # App and Device
    options.set_capability(
        "pCloudy_ApplicationName",
        PCLOUDY_APP_NAME
    )

    options.set_capability(
        "pCloudy_DeviceName",
        DEVICE_NAME
    )

    options.set_capability(
        "pCloudy_DeviceVersion",
        IOS_VERSION
    )

    options.set_capability(
        "pCloudy_DurationInMinutes",
        20
    )

    # Performance / Observability
    options.set_capability(
        "pCloudy_EnablePerformanceData",
        True
    )

    options.set_capability(
        "appPerformance",
        True
    )

    options.set_capability(
        "pCloudy_EnableVideo",
        True
    )

    options.set_capability(
        "pCloudy_EnableDeviceLogs",
        True
    )

    # Optional network logs (if supported on iOS)
    options.set_capability(
        "pCloudy_EnableNetworkLogs",
        True
    )

    # pCloudy Build Grouping
    options.set_capability(
        "project",
        "MyDemoApp-iOS"
    )

    options.set_capability(
        "build",
        "Appium Build"
    )

    options.set_capability(
        "name",
        "iOS Performance Observability"
    )

    # Appium Version
    options.set_capability(
        "appiumVersion",
        "3.8.0"
    )

    print("\n===== pCloudy iOS Configuration =====")
    print(f"Device      : {DEVICE_NAME}")
    print(f"iOS Version : {IOS_VERSION}")
    print(f"Bundle ID   : {BUNDLE_ID}")
    print(f"Application : {PCLOUDY_APP_NAME}")
    print("Performance : Enabled")
    print("Video       : Enabled")
    print("Device Logs : Enabled")
    print("Network Logs: Enabled")
    print("=====================================\n")

    driver = webdriver.Remote(
        command_executor=PCLOUDY_APPIUM_URL,
        options=options
    )

    print("Appium session created")
    print(f"Appium Driver Session ID: {driver.session_id}")

    return driver


# ============================================================
# CAPTURE OBSERVABILITY SESSION ID
# Priority:
#   1) mobile:prsession:id  (APM / Observability ID)
#   2) mobile:session:id
#   3) driver.session_id
# ============================================================

def get_observability_session_id(driver):

    print("\n========== SESSION ID DEBUG ==========")
    appium_driver_session_id = getattr(driver, "session_id", None)
    print(f"Appium driver.session_id: {appium_driver_session_id}")

    observability_session_id = None

    # 1) Try mobile:prsession:id (performance / APM session)
    try:
        pr_result = driver.execute_script(
            "mobile:prsession:id",
            {}
        )
        print(f"mobile:prsession:id raw result: {pr_result!r}")

        if isinstance(pr_result, dict):
            observability_session_id = (
                pr_result.get("sessionId")
                or pr_result.get("session_id")
                or pr_result.get("id")
                or pr_result.get("prSessionId")
                or pr_result.get("prsessionId")
            )
        elif pr_result is not None:
            observability_session_id = str(pr_result).strip()

        if observability_session_id:
            print(
                f"Using mobile:prsession:id value: "
                f"{observability_session_id}"
            )
    except Exception as exc:
        print(
            f"WARNING: mobile:prsession:id failed "
            f"(may not be supported): {exc}"
        )

    # 2) Fallback: mobile:session:id
    if not observability_session_id:
        try:
            session_id_result = driver.execute_script(
                "mobile:session:id",
                {}
            )
            print(
                f"mobile:session:id raw result: "
                f"{session_id_result!r}"
            )

            if isinstance(session_id_result, dict):
                observability_session_id = (
                    session_id_result.get("sessionId")
                    or session_id_result.get("session_id")
                    or session_id_result.get("id")
                )
            elif session_id_result is not None:
                observability_session_id = str(
                    session_id_result
                ).strip()

            if observability_session_id:
                print(
                    f"Using mobile:session:id value: "
                    f"{observability_session_id}"
                )
        except Exception as exc:
            print(
                f"WARNING: mobile:session:id failed: {exc}"
            )

    # 3) Final fallback: driver.session_id
    if not observability_session_id and appium_driver_session_id:
        observability_session_id = str(
            appium_driver_session_id
        ).strip()
        print(
            f"Using Appium driver.session_id as fallback: "
            f"{observability_session_id}"
        )

    print(
        f"Final Session ID selected for Observability: "
        f"{observability_session_id}"
    )
    print(
        "Session ID comparison with Appium ID: "
        f"{str(appium_driver_session_id) == str(observability_session_id)}"
    )
    print("======================================\n")

    return observability_session_id


# ============================================================
# PCLOUDY STEP REPORTING
# ============================================================

def report_step(
    driver,
    step_name,
    start_time,
    end_time,
    status,
    reason="",
    stack_trace=""
):

    params = {
        "stepName": step_name,
        "startTime": start_time,
        "endTime": end_time,
        "stepStatus": status,
        "reason": reason,
        "stackTrace": stack_trace,
    }

    print("\n===== pCloudy Step Report =====")
    print(params)

    try:

        driver.execute_script(
            "mobile:report:step",
            params
        )

    except Exception as exc:

        print(
            f"Warning: Could not report step: {exc}"
        )


# ============================================================
# EXECUTE TEST STEP
# ============================================================

def execute_step(driver, step_name, action):

    start_time = get_time()

    try:

        action()

        end_time = get_time()

        report_step(
            driver=driver,
            step_name=step_name,
            start_time=start_time,
            end_time=end_time,
            status="PASS",
        )

        print(f"STEP PASSED: {step_name}")

    except Exception as exc:

        end_time = get_time()

        report_step(
            driver=driver,
            step_name=step_name,
            start_time=start_time,
            end_time=end_time,
            status="FAIL",
            reason=str(exc),
            stack_trace=traceback.format_exc(),
        )

        print(f"STEP FAILED: {step_name}")

        raise


# ============================================================
# APP LIFECYCLE TEST
# ============================================================

@pytest.mark.lifecycle
def test_app_lifecycle():

    driver = None
    observability_session_id = None

    try:

        # ====================================================
        # CREATE APPIUM SESSION
        # ====================================================

        driver = create_driver()

        # Capture session ID while driver session is active
        observability_session_id = get_observability_session_id(
            driver
        )

        # ====================================================
        # STEP 1 - APP LAUNCH AND INITIAL WAIT
        # ====================================================

        execute_step(
            driver,
            "App Launch and Initial Wait",
            lambda: time.sleep(10)
        )

        # ====================================================
        # STEP 2 - BACKGROUND APPLICATION
        # ====================================================

        execute_step(
            driver,
            "Background Application",
            lambda: driver.background_app(5)
        )

        # ====================================================
        # STEP 3 - ACTIVATE APPLICATION
        # ====================================================

        execute_step(
            driver,
            "Activate Application",
            lambda: driver.activate_app(BUNDLE_ID)
        )

        # ====================================================
        # STEP 4 - WAIT AFTER FOREGROUND
        # ====================================================

        execute_step(
            driver,
            "Wait After Foreground",
            lambda: time.sleep(5)
        )

        # ====================================================
        # STEP 5 - TERMINATE APPLICATION
        # ====================================================

        execute_step(
            driver,
            "Terminate Application",
            lambda: driver.terminate_app(BUNDLE_ID)
        )

        # ====================================================
        # STEP 6 - RELAUNCH APPLICATION
        # ====================================================

        execute_step(
            driver,
            "Relaunch Application",
            lambda: driver.activate_app(BUNDLE_ID)
        )

        # ====================================================
        # STEP 7 - WAIT AFTER RELAUNCH
        # ====================================================

        execute_step(
            driver,
            "Wait After Relaunch",
            lambda: time.sleep(8)
        )

        print("\nALL APP LIFECYCLE STEPS PASSED")

    finally:

        # ====================================================
        # CLOSE APPIUM SESSION
        # ====================================================

        if driver is not None:

            print("\nClosing Appium session...")

            try:

                driver.quit()

                print("Appium session closed")

            except Exception as exc:

                print(
                    f"Session close warning: {exc}"
                )

        # ====================================================
        # COLLECT OBSERVABILITY APIs
        # (pcloudy_observability.py already waits 120s internally)
        # ====================================================

        if observability_session_id:

            print("\n==========================================")
            print("Starting App Performance Observability APIs")
            print("==========================================")
            print(
                "[DEBUG] Session ID passed to collect_observability: "
                f"{observability_session_id}"
            )
            print(
                "[DEBUG] PCLOUDY_TOKEN configured: "
                f"{bool(os.getenv('PCLOUDY_TOKEN', '').strip())}"
            )
            print(
                "[DEBUG] PCLOUDY_ORIGIN: "
                f"{os.getenv('PCLOUDY_ORIGIN', 'https://observability-device.pcloudy.com')}"
            )

            try:

                result = collect_observability(
                    session_id=observability_session_id,
                    output_dir=OBSERVABILITY_RESULTS_DIR,
                    token=os.getenv("PCLOUDY_TOKEN", ""),
                    origin=os.getenv(
                        "PCLOUDY_ORIGIN",
                        "https://observability-device.pcloudy.com"
                    ),
                )

                print("\nObservability collection completed")
                print(
                    "Observability summary status: "
                    f"{result.get('status', 'COMPLETED')}"
                )

            except Exception as exc:

                print(
                    "WARNING: Observability collection failed: "
                    f"{exc}"
                )
                traceback.print_exc()

        else:

            print(
                "WARNING: Observability API collection skipped "
                "because session ID was not available."
            )
