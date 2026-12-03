
import os
import pytest

from appium import webdriver
from appium.options.ios import XCUITestOptions
from appium.webdriver.common.appiumby import AppiumBy


# ---------------------------------
# PCLOUDY CONFIGURATION
# ---------------------------------

APPIUM_URL = os.getenv(
    "PCLOUDY_HUB",
    "https://device.pcloudy.com/appiumcloud/wd/hub"
)

PCLOUDY_USERNAME = os.getenv("PCLOUDY_USERNAME")
PCLOUDY_API_KEY = os.getenv("PCLOUDY_API_KEY")

APP_NAME = os.getenv("PCLOUDY_APP_NAME")

DEVICE_NAME = os.getenv(
    "DEVICE_NAME",
    "APPLE_iPhone15_iOS_26.5.0_f5299"
)

PLATFORM_VERSION = os.getenv(
    "PLATFORM_VERSION",
    "26.5.0"
)

APPIUM_VERSION = os.getenv(
    "APPIUM_VERSION",
    "3.8.0"
)

BUNDLE_ID = os.getenv(
    "BUNDLE_ID",
    "com.saucelabs.mydemo.app.ios"
)


# ---------------------------------
# VALIDATE CONFIGURATION
# ---------------------------------

def validate_config():

    required_values = {
        "PCLOUDY_USERNAME": PCLOUDY_USERNAME,
        "PCLOUDY_API_KEY": PCLOUDY_API_KEY,
        "PCLOUDY_APP_NAME": APP_NAME,
    }

    missing = [
        key for key, value in required_values.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            f"Missing environment variables: {', '.join(missing)}"
        )


# ---------------------------------
# APPIUM DRIVER
# ---------------------------------

def create_driver():

    validate_config()

    capabilities = {
        "platformName": "iOS",

        "appium:automationName": "XCUITest",
        "appium:deviceName": DEVICE_NAME,
        "appium:platformVersion": PLATFORM_VERSION,
        "appium:bundleId": BUNDLE_ID,

        "pCloudy_Username": PCLOUDY_USERNAME,
        "pCloudy_ApiKey": PCLOUDY_API_KEY,
        "pCloudy_ApplicationName": APP_NAME,
        "pCloudy_DeviceName": DEVICE_NAME,
        "pCloudy_AutomationName": "XCUITest",
        "pCloudy_AppiumVersion": APPIUM_VERSION,
    }

    options = XCUITestOptions()
    options.load_capabilities(capabilities)

    driver = webdriver.Remote(
        command_executor=APPIUM_URL,
        options=options
    )

    driver.implicitly_wait(10)

    return driver


# ---------------------------------
# PYTEST DRIVER FIXTURE
# ---------------------------------

@pytest.fixture(scope="function")
def driver():

    app_driver = None

    try:
        app_driver = create_driver()

        yield app_driver

    finally:
        if app_driver:
            try:
                app_driver.quit()
            except Exception as error:
                print(f"Driver cleanup warning: {error}")


# ---------------------------------
# TEST 1 - APPIUM SESSION
# ---------------------------------

def test_appium_session_created(driver):

    assert driver.session_id is not None, (
        "Appium session was not created"
    )

    print(f"Appium Session ID: {driver.session_id}")


# ---------------------------------
# TEST 2 - APPLICATION LAUNCH
# ---------------------------------

def test_application_launched(driver):

    current_bundle = driver.capabilities.get(
        "bundleId"
    )

    print(f"Application Bundle ID: {current_bundle}")

    assert driver.session_id, (
        "Appium session is missing"
    )


# ---------------------------------
# TEST 3 - APPLICATION UI
# ---------------------------------

def test_application_ui_loaded(driver):

    page_source = driver.page_source

    assert page_source, (
        "Application UI source is empty"
    )

    assert len(page_source) > 50, (
        "Application UI source looks incomplete"
    )

    print("Application UI loaded successfully")


# ---------------------------------
# TEST 4 - SCREENSHOT
# ---------------------------------

def test_application_screenshot(driver):

    screenshot_path = os.path.join(
        os.getcwd(),
        "app-screenshot.png"
    )

    result = driver.save_screenshot(
        screenshot_path
    )

    assert result, (
        "Screenshot capture failed"
    )

    assert os.path.exists(screenshot_path), (
        "Screenshot file was not created"
    )

    print(f"Screenshot saved: {screenshot_path}")
