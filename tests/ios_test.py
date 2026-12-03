
import os

APP_NAME = os.getenv(
    "PCLOUDY_APP_NAME",
    "MyDemoApp_Resigned1796309001904.ipa",
)

BUNDLE_ID = os.getenv(
    "PCLOUDY_BUNDLE_ID",
    "com.saucelabs.mydemo.app.ios",
)

PCLOUDY_USERNAME = os.getenv("PCLOUDY_USERNAME")
PCLOUDY_API_KEY = os.getenv("PCLOUDY_API_KEY")

APPIUM_URL = os.getenv(
    "PCLOUDY_APPIUM_URL",
    "https://device.pcloudy.com/appiumcloud/wd/hub",
)

DEVICE_NAME = os.getenv(
    "PCLOUDY_DEVICE_NAME",
    "APPLE_iPhone15_iOS_26.5.0_f5299",
)

PLATFORM_VERSION = os.getenv("PCLOUDY_PLATFORM_VERSION", "26.5.0")
APPIUM_VERSION = os.getenv("PCLOUDY_APPIUM_VERSION", "3.8.0")
