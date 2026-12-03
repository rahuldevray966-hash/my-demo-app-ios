
import json
import os
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.ios import XCUITestOptions


# ==============================
# pCloudy / Appium Configuration
# ==============================

APPIUM_URL = os.getenv(
    "PCLOUDY_APPIUM_URL",
    "https://device.pcloudy.com/appiumcloud/wd/hub",
)

PCLOUDY_USERNAME = os.getenv("PCLOUDY_USERNAME")
PCLOUDY_API_KEY = os.getenv("PCLOUDY_API_KEY")

APP_NAME = os.getenv(
    "PCLOUDY_APP_NAME",
    "MyDemoApp_Resigned1796309001904.ipa",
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


# ==============================
# Load Optional Device Capabilities
# ==============================

def load_device_capabilities():
    """
    Load optional capabilities from devices.json.
    If the file is missing, use default iOS capabilities.
    """

    config_path = Path(__file__).resolve().parent.parent / "devices.json"

    if config_path.exists():
        with config_path.open("r", encoding="utf-8") as file:
            config = json.load(file)

        if isinstance(config, dict) and "capabilities" in config:
            config = config["capabilities"]

        if not isinstance(config, dict):
            raise ValueError(
                "devices.json must contain a JSON capabilities object."
            )

        return config.copy()

    print("devices.json not found. Using default capabilities.")

    return {}


# ==============================
# Create Appium Driver
# ==============================

def create_driver():

    if not PCLOUDY_USERNAME:
        raise RuntimeError(
            "PCLOUDY_USERNAME environment variable is missing."
        )

    if not PCLOUDY_API_KEY:
        raise RuntimeError(
            "PCLOUDY_API_KEY environment variable is missing."
        )

    if not APP_NAME:
        raise RuntimeError(
            "PCLOUDY_APP_NAME environment variable is missing."
        )

    capabilities = load_device_capabilities()

    # Standard Appium / iOS capabilities
    capabilities["platformName"] = "iOS"
    capabilities["appium:automationName"] = "XCUITest"
    capabilities["appium:deviceName"] = DEVICE_NAME
    capabilities["appium:platformVersion"] = PLATFORM_VERSION
    capabilities["appium:bundleId"] = BUNDLE_ID
    capabilities["appium:app"] = APP_NAME
    capabilities["appium:noReset"] = False
    capabilities["appium:newCommandTimeout"] = 120

    # pCloudy capabilities
    capabilities["pCloudy_Username"] = PCLOUDY_USERNAME
    capabilities["pCloudy_ApiKey"] = PCLOUDY_API_KEY
    capabilities["pCloudy_ApplicationName"] = APP_NAME
    capabilities["pCloudy_DeviceName"] = DEVICE_NAME
    capabilities["pCloudy_AutomationName"] = "XCUITest"
    capabilities["pCloudy_AppiumVersion"] = APPIUM_VERSION

    options = XCUITestOptions()
    options.load_capabilities(capabilities)

    print("Starting Appium session on pCloudy...")
    print(f"Appium URL: {APPIUM_URL}")
    print(f"Device: {DEVICE_NAME}")
    print(f"iOS Version: {PLATFORM_VERSION}")
    print(f"App: {APP_NAME}")
    print(f"Bundle ID: {BUNDLE_ID}")

    driver = webdriver.Remote(
        command_executor=APPIUM_URL,
        options=options,
    )

    print("Appium session created successfully.")
    print(f"Session ID: {driver.session_id}")

    return driver


# ==============================
# Pytest Driver Fixture
# ==============================

@pytest.fixture
def driver():

    appium_driver = create_driver()

    try:
        yield appium_driver

    finally:
        appium_driver.quit()


# ==============================
# iOS App Launch Test
# ==============================

def test_ios_app_launches_successfully(driver):
    """
    Verify the app starts successfully on the pCloudy iOS device.
    """

    assert driver.session_id is not None, (
        "Appium session was not created."
    )

    current_bundle_id = driver.capabilities.get("bundleId")

    print(f"App bundle ID from session: {current_bundle_id}")

    page_source = driver.page_source

    assert page_source, (
        "App page source is empty. App may not have launched."
    )

    print("iOS app launched successfully.")
    print("Page source retrieved successfully.")
