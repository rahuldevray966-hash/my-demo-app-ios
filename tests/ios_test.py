import os
import time
import pytest

from appium import webdriver
from appium.options.ios import XCUITestOptions

BUNDLE_ID = os.getenv(
    "IOS_BUNDLE_ID",
    "com.saucelabs.mydemo.app.ios"
)

DEVICE_NAME = os.getenv(
    "PCLOUDY_DEVICE_NAME",
    "APPLE_iPhone15_iOS_26.5.0_f5299"
)

IOS_VERSION = os.getenv("PCLOUDY_IOS_VERSION", "26.5.0")

PCLOUDY_USERNAME = os.environ["PCLOUDY_USERNAME"]
PCLOUDY_API_KEY = os.environ["PCLOUDY_API_KEY"]

PCLOUDY_APP_NAME = os.getenv(
    "PCLOUDY_APP_NAME",
    "MyDemoApp.ipa"
)

PCLOUDY_APPIUM_URL = (
    "https://device.pcloudy.com/appiumcloud/wd/hub"
)


def create_driver():

    options = XCUITestOptions()

    options.set_capability("platformName", "iOS")
    options.set_capability("appium:automationName", "XCUITest")
    options.set_capability("appium:bundleId", BUNDLE_ID)
    options.set_capability("appium:noReset", False)
    options.set_capability("appium:newCommandTimeout", 600)

    pcloudy_options = {
        "pCloudy_Username": PCLOUDY_USERNAME,
        "pCloudy_ApiKey": PCLOUDY_API_KEY,
        "pCloudy_ApplicationName": PCLOUDY_APP_NAME,
        "pCloudy_DeviceName": DEVICE_NAME,
        "pCloudy_DeviceVersion": IOS_VERSION,
        "pCloudy_EnableVideo": False,
        "pCloudy_EnablePerformanceData": True,
        "pCloudy_EnableDeviceLogs": False,
        "appiumVersion": "3.8.0",
    }

    options.set_capability(
        "pcloudy:options",
        pcloudy_options
    )

    print(f"Device: {DEVICE_NAME}")
    print(f"iOS Version: {IOS_VERSION}")
    print(f"Bundle ID: {BUNDLE_ID}")
    print(f"Application: {PCLOUDY_APP_NAME}")

    driver = webdriver.Remote(
        command_executor=PCLOUDY_APPIUM_URL,
        options=options
    )

    print("Appium session created successfully")
    print(f"Session ID: {driver.session_id}")

    return driver


@pytest.mark.lifecycle
def test_app_lifecycle():

    driver = None

    try:
        driver = create_driver()

        print("Step 1: App launched")
        time.sleep(10)

        print("Step 2: Background app")
        driver.background_app(5)

        print("Step 3: Activate app")
        driver.activate_app(BUNDLE_ID)
        time.sleep(5)

        print("Step 4: Terminate app")
        driver.terminate_app(BUNDLE_ID)
        time.sleep(3)

        print("Step 5: Relaunch app")
        driver.activate_app(BUNDLE_ID)
        time.sleep(8)

        print("APP LIFECYCLE TEST PASSED")

    finally:
        if driver:
            print("Closing Appium session...")
            driver.quit()
            print("Appium session closed")
