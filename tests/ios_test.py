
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

    hub_url = os.environ.get(
        "PCLOUDY_APPIUM_URL",
        "https://device.pcloudy.com/appiumcloud/wd/hub"
    )

    app_name = os.environ.get("PCLOUDY_APP_NAME")

    if not username:
        pytest.fail("PCLOUDY_USERNAME missing from GitHub Secrets")

    if not api_key:
        pytest.fail("PCLOUDY_API_KEY missing from GitHub Secrets")

    if not app_name:
        pytest.fail("PCLOUDY_APP_NAME missing from GitHub Actions")

    if "pcloudy:options" not in config:
        config["pcloudy:options"] = {}

    pcloudy_options = config["pcloudy:options"]

    pcloudy_options["pCloudy_Username"] = username
    pcloudy_options["pCloudy_ApiKey"] = api_key
    pcloudy_options["pCloudy_ApplicationName"] = app_name

    options = XCUITestOptions()
    options.load_capabilities(config)

    driver = None

    try:
        driver = webdriver.Remote(
            command_executor=hub_url,
            options=options
        )

        driver.implicitly_wait(10)

        os.makedirs("screenshots", exist_ok=True)
        os.makedirs("reports", exist_ok=True)

        yield driver

    except Exception:
        if driver:
            try:
                driver.save_screenshot(
                    "screenshots/ios-test-failure.png"
                )

                with open(
                    "reports/failure-page-source.xml",
                    "w",
                    encoding="utf-8"
                ) as file:
                    file.write(driver.page_source)

            except Exception:
                pass

        raise

    finally:
        if driver:
            driver.quit()


def test_ios_app_launch(driver):

    page_source = driver.page_source

    assert page_source, "App UI source is empty"

    driver.save_screenshot(
        "screenshots/ios-home-screen.png"
    )

    with open(
        "reports/page-source.xml",
        "w",
        encoding="utf-8"
    ) as file:
        file.write(page_source)

    print("iOS app launched successfully on pCloudy!")
