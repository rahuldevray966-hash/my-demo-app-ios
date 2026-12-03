
import os
import json
import pytest

from appium import webdriver
from appium.options.ios import XCUITestOptions


@pytest.fixture
def driver():

    config_path = os.path.join(
        os.path.dirname(__file__),
        "devices.json"
    )

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    username = os.environ.get("PCLOUDY_USERNAME")
    api_key = os.environ.get("PCLOUDY_API_KEY")
    hub_url = os.environ.get("PCLOUDY_APPIUM_URL")

    if not username:
        raise RuntimeError("PCLOUDY_USERNAME GitHub Secret missing")

    if not api_key:
        raise RuntimeError("PCLOUDY_API_KEY GitHub Secret missing")

    if not hub_url:
        raise RuntimeError("PCLOUDY_APPIUM_URL is missing")

    app_name = os.environ.get("PCLOUDY_APP_NAME")

    if not app_name:
        raise RuntimeError(
            "PCLOUDY_APP_NAME GitHub Variable missing. "
            "Use the uploaded/resigned IPA name from pCloudy."
        )

    # pCloudy specific capabilities
    config["appium:pCloudy_Username"] = username
    config["appium:pCloudy_ApiKey"] = api_key
    config["appium:pCloudy_ApplicationName"] = app_name

    options = XCUITestOptions()
    options.load_capabilities(config)

    driver = webdriver.Remote(
        command_executor=hub_url,
        options=options
    )

    driver.implicitly_wait(10)

    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    yield driver

    driver.quit()


def test_ios_app_launch(driver):

    # Verify that app session is active and UI is accessible
    page_source = driver.page_source

    assert page_source, "App UI source is empty"

    # Save screenshot for observability
    driver.save_screenshot(
        "screenshots/ios-home-screen.png"
    )

    # Save page source
    with open(
        "reports/page-source.xml",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(page_source)

    print("iOS app launched successfully on pCloudy!")
