from appium import webdriver
from appium.options.android import UiAutomator2Options
from config.variables import XML_PATH, SCREEN

options = UiAutomator2Options().load_capabilities({
  "platformName": "Android",
  "appium:automationName": "UiAutomator2",
  "appium:deviceName": "emulator-5554",
  "appium:platformVersion": "16",
  "appium:appPackage": "com.android.settings",
  "appium:appActivity": ".Settings"
})

driver = webdriver.Remote(
    "http://127.0.0.1:4723",
    options=options
)

# Get current screen XML
xml = driver.page_source

# Save to file
with open(XML_PATH, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"XML saved to {XML_PATH} for screen: {SCREEN}")

driver.quit()