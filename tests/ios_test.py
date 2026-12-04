
import os
import time
import pytest

from appium import webdriver
from appium.options.ios import XCUITestOptions
from pcloudy_observability import collect_observability

BUNDLE_ID = os.getenv("IOS_BUNDLE_ID", "com.saucelabs.mydemo.app.ios")
DEVICE_NAME = os.getenv("PCLOUDY_DEVICE_NAME", "APPLE_iPhone15_iOS_26.5.0_f5299")
IOS_VERSION = os.getenv("PCLOUDY_IOS_VERSION", "26.5.0")

PCLOUDY_USERNAME = os.environ["PCLOUDY_USERNAME"]
PCLOUDY_API_KEY = os.environ["PCLOUDY_API_KEY"]
PCLOUDY_APP_NAME = os.getenv("PCLOUDY_APP_NAME", "MyDemoApp.ipa")

PCLOUDY_APPIUM_URL = "https://device.pcloudy.com/appiumcloud/wd/hub"

PERFORMANCE_DATA = os.getenv(
    "PCLOUDY_ENABLE_PERFORMANCE_DATA", "true"
).lower() == "true"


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
        "pCloudy_EnablePerformanceData": PERFORMANCE_DATA,
        "pCloudy_EnableDeviceLogs": False,
        "appiumVersion": "3.8.0",
    }

    options.set_capability("pcloudy:options", pcloudy_options)

    print(f"Device: {DEVICE_NAME}")
    print(f"iOS Version: {IOS_VERSION}")
    print(f"Bundle ID: {BUNDLE_ID}")
    print(f"App: {PCLOUDY_APP_NAME}")
    print(f"Performance Data: {PERFORMANCE_DATA}")

    last_error = None

    for attempt in range(1, 4):
        try:
            print(f"Creating Appium session ({attempt}/3)...")

            driver = webdriver.Remote(
                command_executor=PCLOUDY_APPIUM_URL,
                options=options,
            )

            print("Appium session created successfully")
            return driver

        except Exception as exc:
            last_error = exc
            print(f"Session attempt {attempt} failed: {exc}")

            if attempt < 3:
                time.sleep(15)

    raise RuntimeError(
        f"Could not create pCloudy session for {DEVICE_NAME}"
    ) from last_error


@pytest.mark.lifecycle
def test_app_lifecycle():
    driver = None
    observability_session_id = None

    try:
        driver = create_driver()

        appium_session_id = getattr(driver, "session_id", None)

        print("========== SESSION ID DEBUG ==========")
        print(f"Appium session ID: {appium_session_id}")

        try:
            result = driver.execute_script(
                "mobile:session:id",
                {}
            )

            print(f"mobile:session:id result: {result!r}")

            if isinstance(result, dict):
                observability_session_id = (
                    result.get("sessionId")
                    or result.get("session_id")
                    or result.get("id")
                )

            elif result is not None:
                observability_session_id = str(result).strip()

            print(
                "Session ID comparison: "
                f"{str(appium_session_id) == str(observability_session_id)}"
            )

        except Exception as exc:
            print(f"WARNING: mobile:session:id unavailable: {exc}")

            # Fallback to standard Appium session ID
            observability_session_id = appium_session_id

        print(
            f"Observability Session ID: "
            f"{observability_session_id}"
        )

        print("Step 1: Waiting after app launch")
        time.sleep(10)

        print("Step 2: Background application")
        driver.background_app(5)

        print("Step 3: Bring application to foreground")
        driver.activate_app(BUNDLE_ID)
        time.sleep(5)

        print("Step 4: Terminate application")
        driver.terminate_app(BUNDLE_ID)
        time.sleep(3)

        print("Step 5: Relaunch application")
        driver.activate_app(BUNDLE_ID)
        time.sleep(8)

        print("APP LIFECYCLE TEST PASSED")

    finally:
        if driver is not None:

            print("Ending Appium session...")

            try:
                driver.quit()
                print("Appium session closed successfully")

            except Exception as exc:
                print(f"Warning while closing session: {exc}")

            if observability_session_id:

                print("Collecting pCloudy observability data...")

                result = collect_observability(
                    session_id=observability_session_id,
                    output_dir=os.getenv(
                        "PCLOUDY_RESULTS_DIR",
                        "performance-results/observability",
                    ),
                    token=os.getenv("PCLOUDY_TOKEN", ""),
                    origin=os.getenv(
                        "PCLOUDY_ORIGIN",
                        "https://observability-device.pcloudy.com",
                    ),
                )

                print(
                    "Observability status: "
                    f"{result.get('status', 'UNKNOWN')}"
                )

                print(
                    f"Success: {result.get('success_count', 0)}, "
                    f"Failures: {result.get('failure_count', 0)}"
                )

            else:
                print(
                    "WARNING: Observability collection skipped "
                    "because session ID was unavailable."
                )
