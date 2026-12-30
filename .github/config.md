# iOS Appium Tests on pCloudy — Configuration

## Global Variables (Workflow `env`)

| Variable | Value | Purpose |
|----------|-------|---------|
| `TARGET_BRANCH` | `main` | Branch used for artifact search |
| `APP_NAME` | `MyDemoApp` | App display name |
| `IPA_ARTIFACT_NAME` | `MyDemoApp-iOS-IPA` | Long-retention artifact name |
| `IPA_FILENAME` | `MyDemoApp.ipa` | IPA file name |
| `BUNDLE_ID` | `com.saucelabs.mydemo.app.ios` | Expected Bundle ID |
| `WORKSPACE` | `My Demo App.xcworkspace` | Xcode workspace |
| `SCHEME` | `My Demo App` | Xcode scheme |
| `APP_PRODUCT_NAME` | `My Demo App` | Built `.app` folder name |
| `PCLOUDY_IOS_VERSION` | `26.5.0` | Passed to test (informational) |
| `PCLOUDY_APPIUM_VERSION` | `3.8.0` | Appium version on pCloudy |
| `PCLOUDY_API_URL` | `https://device.pcloudy.com` | pCloudy API base |
| `PCLOUDY_OBS_URL` | `https://observability-backend.pcloudy.com` | Observability backend |
| `PCLOUDY_ORIGIN` | `https://observability-device.pcloudy.com` | Observability origin |
| `IPA_RETENTION_DAYS` | `90` | Long-term IPA artifact retention |
| `TEMP_ARTIFACT_RETENTION` | `1` | Temporary artifacts retention |
| `REPORT_RETENTION_DAYS` | `30` | Test reports retention |


## Test Runtime Environment Variables

| Variable | Source | Purpose |
|----------|--------|---------|
| `PCLOUDY_USERNAME` | GitHub secret | pCloudy login |
| `PCLOUDY_API_KEY` | GitHub secret | pCloudy API key |
| `PCLOUDY_TOKEN` | Generated in workflow | Session token |
| `PCLOUDY_APP_NAME` | Resign step output | Resigned IPA filename |
| `PCLOUDY_DEVICE_NAME` | Dynamic from devices.json | Target device |
| `PCLOUDY_IOS_VERSION` | Workflow env | iOS version string |
| `PCLOUDY_APPIUM_VERSION` | Workflow env | Appium version |
| `IOS_BUNDLE_ID` | Workflow env | Bundle ID for launch |
| `PCLOUDY_OBS_URL` | Workflow env | Observability API |
| `PCLOUDY_ORIGIN` | Workflow env | Observability origin |

## Key pCloudy Capabilities Used in Tests

- `Pcloudy_ApplicationName` → resigned IPA filename
- `Pcloudy_DeviceFullName` → dynamically selected device
- `appium:bundleId` → `com.saucelabs.mydemo.app.ios`
- `appium:fullReset` → `true`
- Performance / Video / Device Logs / Network Logs → enabled

