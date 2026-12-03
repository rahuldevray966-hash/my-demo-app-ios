
import os

import pytest
from appium import webdriver
from appium.options.ios import XCUITestOptions


# =========================
# pCloudy Configuration
# =========================

APPIUM_URL = os.getenv(
    "PCLOUDY_APPIUM_URL",
    "https://device.pcloudy.com/appiumcloud/wd/hub",
)

PCLOUDY_USERNAME = os.getenv("PCLOUDY_USERNAME")
PCLOUDY_API_KEY = os.getenv("PCLOUDY_API_KEY")

APP_NAME = (
    os.getenv("PCLOUDY_APP_NAME")
    or "MyDemoApp_Resigned1796309001904.ipa"
)

BUNDLE_ID = os.getenv(
    "PCLOUDY_BUNDLE_ID",
    "com.saucelabs.mydemo.app.ios",
)

DEVICE_NAME = os.getenv(
    "PCLOUDY_DEVICE_NAME",
    "APPLE_iPhone15_iOS_26.5.0_f5299",
)

PLATFORM_VERSION = os.getenv(
    "PCLOUDY_PLATFORM_VERSION",
    "26.5.0",
)

APPIUM_VERSION = os.getenv(
    "PCLOUDY_APPIUM_VERSION",
    "3.8.0",
)


# =========================
# Create Appium Driver
# =========================

def create_driver():

    if not PCLOUDY_USERNAME:
        raise RuntimeError("PCLOUDY_USERNAME is missing.")

    if not PCLOUDY_API_KEY:
        raise RuntimeError("PCLOUDY_API_KEY is missing.")

    if not APP_NAME.strip():
        raise RuntimeError("PCLOUDY_APP_NAME is empty.")

    capabilities = {
        "platformName": "iOS",
        "appium:automationName": "XCUITest",
        "appium:deviceName": DEVICE_NAME,
        "appium:platformVersion": PLATFORM_VERSION,
        "appium:bundleId": BUNDLE_ID,
        "appium:app": APP_NAME,
        "appium:noReset": False,
        "appium:newCommandTimeout": 120,

        # pCloudy capabilities
        "pCloudy_Username": PCLOUDY_USERNAME,
        "pCloudy_ApiKey": PCLOUDY_API_KEY,
        "pCloudy_ApplicationName": APP_NAME,
        "pCloudy_DeviceName": DEVICE_NAME,
        "pCloudy_AutomationName": "XCUITest",
        "pCloudy_AppiumVersion": APPIUM_VERSION,
    }

    options = XCUITestOptions()
    options.load_capabilities(capabilities)

    print("Connecting to pCloudy Appium...")
    print(f"Device: {DEVICE_NAME}")
    print(f"iOS Version: {PLATFORM_VERSION}")
    print(f"App Name: {APP_NAME}")
    print(f"Bundle ID: {BUNDLE_ID}")

    driver = webdriver.Remote(
        command_executor=APPIUM_URL,
        options=options,
    )

    print("Appium session created successfully.")

    return driver


# =========================
# Pytest Fixture
# =========================

@pytest.fixture
def driver():

    appium_driver = create_driver()

    try:
        yield appium_driver

    finally:
        appium_driver.quit()


# =========================
# iOS App Launch Test
# =========================

def test_ios_app_launches_successfully(driver):

    assert driver.session_id is not None, (
        "Appium session was not created."
    )

    page_source = driver.page_source

    assert page_source, (
        "App page source is empty."
    )

    print("iOS app launched successfully.")
    print("Page source retrieved successfully.")
