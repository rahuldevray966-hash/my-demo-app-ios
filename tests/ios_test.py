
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

    with open(config_path, "r") as file:
        config = json.load(file)

    # pCloudy-generated capabilities should be added here
    # including app name / app reference and cloud device settings

    options = XCUITestOptions()
    options.load_capabilities(config)

    hub_url = os.environ["PCLOUDY_APPIUM_URL"]

    driver = webdriver.Remote(
        command_executor=hub_url,
        options=options
    )

    os.makedirs("screenshots", exist_ok=True)
    os.makedirs("reports", exist_ok=True)

    yield driver

    driver.quit()


def test_ios_app_launch(driver):
    page_source = driver.page_source

    assert page_source, "App UI is empty"

    driver.save_screenshot(
        "screenshots/ios-home-screen.png"
    )

    with open(
        "reports/page-source.xml",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(page_source)

    print("App launched successfully on pCloudy!")
