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

    # ---------- Basic ----------
    options.set_capability("platformName", "iOS")
    options.set_capability("appium:automationName", "XCUITest")
    options.set_capability("appium:deviceName", DEVICE_NAME)
    options.set_capability("appium:platformVersion", IOS_VERSION)
    options.set_capability("appium:newCommandTimeout", 600)
    options.set_capability("appium:wdaLaunchTimeout", 120000)
    options.set_capability("appium:wdaConnectionTimeout", 120000)

    # ---------- Important: Do NOT force bundleId when using ApplicationName ----------
    # options.set_capability("appium:bundleId", BUNDLE_ID)   # ← intentionally removed

    options.set_capability("appium:noReset", False)
    options.set_capability("appium:fullReset", False)

    # ---------- pCloudy Authentication ----------
    options.set_capability("pCloudy_Username", PCLOUDY_USERNAME)
    options.set_capability("pCloudy_ApiKey", PCLOUDY_API_KEY)

    # ---------- App Installation ----------
    options.set_capability("pCloudy_ApplicationName", PCLOUDY_APP_NAME)

    # ---------- Device ----------
    options.set_capability("pCloudy_DeviceName", DEVICE_NAME)
    options.set_capability("pCloudy_DeviceVersion", IOS_VERSION)
    options.set_capability("pCloudy_DurationInMinutes", 20)

    # ---------- Performance / Observability ----------
    options.set_capability("pCloudy_EnablePerformanceData", True)
    options.set_capability("appPerformance", True)
    options.set_capability("pCloudy_EnableVideo", True)
    options.set_capability("pCloudy_EnableDeviceLogs", True)

    # ---------- Build Grouping (Observability isi build ke under dikhe) ----------
    options.set_capability("project", "MyDemoApp-iOS")
    options.set_capability("build", "Appium Build")          # Fixed name
    options.set_capability("name", "iOS Performance Observability")

    # ---------- Appium Version ----------
    options.set_capability("appiumVersion", "3.8.0")

    print("\n===== pCloudy iOS Configuration =====")
    print(f"Device      : {DEVICE_NAME}")
    print(f"iOS Version : {IOS_VERSION}")
    print(f"Application : {PCLOUDY_APP_NAME}")
    print(f"Build Name  : Appium Build")
    print("Performance : Enabled")
    print("Video       : Enabled")
    print("Device Logs : Enabled")
    print("=====================================\n")

    driver = webdriver.Remote(
        command_executor=PCLOUDY_APPIUM_URL,
        options=options
    )

    print("Appium session created successfully")
    print(f"Appium Driver Session ID: {driver.session_id}")

    return driver


# ============================================================
# GET ACTUAL BUNDLE ID AFTER SESSION START
# ============================================================

def get_actual_bundle_id(driver):
    """
    Session start hone ke baad actual installed bundle id nikalta hai.
    """
    try:
        caps = driver.capabilities or {}
        actual = (
            caps.get("bundleId")
            or caps.get("appium:bundleId")
            or BUNDLE_ID
        )
        print(f"Actual Bundle ID on device: {actual}")
        return actual
    except Exception as exc:
        print(f"Warning: Could not read actual bundleId: {exc}")
        return BUNDLE_ID


# ============================================================
# CAPTURE OBSERVABILITY SESSION ID
# ============================================================

def get_observability_session_id(driver):
    print("\nCapturing pCloudy Observability Session ID...")

    try:
        result = driver.execute_script("mobile:session:id", {})
        print(f"mobile:session:id result: {result!r}")

        if isinstance(result, dict):
            session_id = (
                result.get("sessionId")
                or result.get("session_id")
                or result.get("id")
            )
        elif result is not None:
            session_id = str(result).strip()
        else:
            session_id = None

        if session_id:
            print("Observability Session ID captured successfully")
            return session_id

    except Exception as exc:
        print(f"Warning: mobile:session:id command failed: {exc}")

    # Fallback
    fallback_session_id = getattr(driver, "session_id", None)
    if fallback_session_id:
        print(f"Using Appium driver.session_id as fallback: {fallback_session_id}")
        return fallback_session_id

    print("ERROR: Could not capture Observability Session ID")
    return None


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
        driver.execute_script("mobile:report:step", params)
    except Exception as exc:
        print(f"Warning: Could not report step: {exc}")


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
    actual_bundle_id = BUNDLE_ID

    try:
        # ====================================================
        # CREATE APPIUM SESSION
        # ====================================================
        driver = create_driver()

        # Actual installed bundle id nikal lo
        actual_bundle_id = get_actual_bundle_id(driver)

        # Capture session ID while driver is still alive
        observability_session_id = get_observability_session_id(driver)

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
            lambda: driver.activate_app(actual_bundle_id)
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
            lambda: driver.terminate_app(actual_bundle_id)
        )

        # ====================================================
        # STEP 6 - RELAUNCH APPLICATION
        # ====================================================
        execute_step(
            driver,
            "Relaunch Application",
            lambda: driver.activate_app(actual_bundle_id)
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
                print(f"Session close warning: {exc}")

        # ====================================================
        # WAIT FOR PCLOUDY PERFORMANCE DATA
        # ====================================================
        if observability_session_id:
            print("\n==========================================")
            print("Waiting 60 seconds for pCloudy performance data")
            print("==========================================")
            time.sleep(60)

            print("\n==========================================")
            print("Starting App Performance Observability APIs")
            print("==========================================")

            try:
                result = collect_observability(
                    session_id=observability_session_id,
                    output_dir=OBSERVABILITY_RESULTS_DIR,
                )

                print("\nObservability collection completed")
                print(
                    "Observability summary status: "
                    f"{result.get('status', 'COMPLETED')}"
                )

            except Exception as exc:
                print(f"WARNING: Observability collection failed: {exc}")
                traceback.print_exc()
        else:
            print(
                "WARNING: Observability API collection skipped "
                "because session ID was not available."
            )
