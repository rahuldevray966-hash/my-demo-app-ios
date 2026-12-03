import pytest
from appium import webdriver
from appium.options.ios import XCUITestOptions


def create_driver():
    capabilities = {
        "platformName": "iOS",
        "appium:automationName": "XCUITest",
        "appium:deviceName": DEVICE_NAME,
        "appium:platformVersion": PLATFORM_VERSION,
        "appium:bundleId": BUNDLE_ID,
        "appium:app": APP_NAME,
        "pCloudy_Username": PCLOUDY_USERNAME,
        "pCloudy_ApiKey": PCLOUDY_API_KEY,
        "pCloudy_ApplicationName": APP_NAME,
        "pCloudy_AppiumVersion": APPIUM_VERSION,
    }

    options = XCUITestOptions()
    options.load_capabilities(capabilities)

    return webdriver.Remote(
        command_executor=APPIUM_URL,
        options=options,
    )


@pytest.fixture
def driver():
    appium_driver = create_driver()
    yield appium_driver
    appium_driver.quit()


def test_ios_app_launches_successfully(driver):
    assert driver.session_id is not None

    page_source = driver.page_source

    assert page_source, "App page source is empty."

    print("iOS app launched successfully.")
