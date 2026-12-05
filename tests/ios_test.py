import os
import time
import traceback
from datetime import datetime

import pytest
from appium import webdriver
from appium.options.ios import XCUITestOptions


BUNDLE_ID = os.getenv("IOS_BUNDLE_ID", "com.saucelabs.mydemo.app.ios")
DEVICE_NAME = os.getenv("PCLOUDY_DEVICE_NAME", "APPLE_iPhone15_iOS_26.5.0_f5299")
IOS_VERSION = os.getenv("PCLOUDY_IOS_VERSION", "26.5.0")

PCLOUDY_USERNAME = os.environ["PCLOUDY_USERNAME"]
PCLOUDY_API_KEY = os.environ["PCLOUDY_API_KEY"]
PCLOUDY_APP_NAME = os.getenv("PCLOUDY_APP_NAME", "MyDemoApp.ipa")

PCLOUDY_APPIUM_URL = "https://device.pcloudy.com/appiumcloud/wd/hub"


def get_time():
    return datetime.now().strftime("%d/%m/%Y %H:%M:%S")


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
    options.set_capability("pCloudy_Username", PCLOUDY_USERNAME)
    options.set_capability("pCloudy_ApiKey", PCLOUDY_API_KEY)

    # App & Device
    options.set_capability("pCloudy_ApplicationName", PCLOUDY_APP_NAME)
    options.set_capability("pCloudy_DeviceName", DEVICE_NAME)
    options.set_capability("pCloudy_DeviceVersion", IOS_VERSION)
    options.set_capability("pCloudy_DurationInMinutes", 20)

    # ========== PERFORMANCE / OBSERVABILITY ==========
    options.set_capability("pCloudy_EnablePerformanceData", True)   # Legacy
    options.set_capability("appPerformance", True)                  # Official recommended
    options.set_capability("pCloudy_EnableVideo", True)
    options.set_capability("pCloudy_EnableDeviceLogs", True)

    # Better reporting grouping
    options.set_capability("project", "MyDemoApp-iOS")
    options.set_capability("build", f"GitHub-Run-{os.getenv('GITHUB_RUN_NUMBER', 'local')}")
    options.set_capability("name", "App Lifecycle Performance Test")

    # Appium version
    options.set_capability("appiumVersion", "3.8.0")

    print("\n===== pCloudy iOS Configuration =====")
    print(f"Device      : {DEVICE_NAME}")
    print(f"iOS Version : {IOS_VERSION}")
    print(f"Bundle ID   : {BUNDLE_ID}")
    print(f"Application : {PCLOUDY_APP_NAME}")
    print("Performance : Enabled (appPerformance + pCloudy_EnablePerformanceData)")
    print("Video       : Enabled")
    print("Device Logs : Enabled")
    print("=====================================\n")

    driver = webdriver.Remote(
        command_executor=PCLOUDY_APPIUM_URL,
        options=options
    )

    print("Appium session created")
    print(f"Session ID: {driver.session_id}")

    return driver


def report_step(driver, step_name, start_time, end_time, status, reason="", stack_trace=""):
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
    except Exception as e:
        print(f"Warning: Could not report step → {e}")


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


@pytest.mark.lifecycle
def test_app_lifecycle():
    driver = None

    try:
        driver = create_driver()

        execute_step(
            driver,
            "App Launch and Initial Wait",
            lambda: time.sleep(10)
        )

        execute_step(
            driver,
            "Background Application",
            lambda: driver.background_app(5)
        )

        execute_step(
            driver,
            "Activate Application",
            lambda: driver.activate_app(BUNDLE_ID)
        )

        execute_step(
            driver,
            "Wait After Foreground",
            lambda: time.sleep(5)
        )

        execute_step(
            driver,
            "Terminate Application",
            lambda: driver.terminate_app(BUNDLE_ID)
        )

        execute_step(
            driver,
            "Relaunch Application",
            lambda: driver.activate_app(BUNDLE_ID)
        )

        execute_step(
            driver,
            "Wait After Relaunch",
            lambda: time.sleep(8)
        )

        print("\nALL APP LIFECYCLE STEPS PASSED")

    finally:
        if driver is not None:
            print("Closing Appium session...")
            try:
                driver.quit()
                print("Appium session closed")
            except Exception as exc:
                print(f"Session close warning: {exc}")
