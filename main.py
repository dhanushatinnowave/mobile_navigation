from __future__ import annotations

from typing import TYPE_CHECKING

from appium import webdriver
from appium.options.android import UiAutomator2Options
from config.variables import XML_PATH

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver

options: UiAutomator2Options = UiAutomator2Options().load_capabilities({
  "platformName": "Android",
  "appium:automationName": "UiAutomator2",
  "appium:deviceName": "emulator-5554",
  "appium:platformVersion": "16",
  "appium:appPackage": "com.android.settings",
  "appium:appActivity": ".Settings"
})

driver: AppiumWebDriver = webdriver.Remote(
    "http://127.0.0.1:4723",
    options=options
)

# Get current screen XML
xml: str = driver.page_source

# Save to file
with open(XML_PATH, "w", encoding="utf-8") as f:
    f.write(xml)

print(f"XML saved to {XML_PATH} successfully.")

driver.quit()