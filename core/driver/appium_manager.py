"""
Name: appium_manager.py
Description: Manages the creation, configuration, and lifecycle of the Appium WebDriver session.
Used by: main.py
"""

from appium import webdriver
from appium.options.android import UiAutomator2Options
from config.settings import settings
from _types.types import Driver

class AppiumManager:
    """Manages the creation and lifecycle of the Appium driver."""

    def create_driver(self) -> Driver:
        """
        Creates and returns a new Appium driver session based on configuration settings.
        """
        try:
            options = UiAutomator2Options().load_capabilities({
                "platformName": settings.PLATFORM_NAME,
                "appium:automationName": settings.AUTOMATION_NAME,
                "appium:deviceName": settings.DEVICE_NAME,
                "appium:platformVersion": settings.PLATFORM_VERSION,
                "appium:appPackage": settings.APP_PACKAGE,
                "appium:appActivity": settings.APP_ACTIVITY
            })

            driver: Driver = webdriver.Remote(
                settings.SERVER_URL,
                options=options
            )

            print("Appium driver created successfully.")
            return driver
        except Exception as e:
            print(f"Error occurred while creating Appium driver: {e}")
            raise

    def stop_driver(self, driver: Driver) -> None:
        """
        Quits the Appium driver session.
        """
        if driver:
            driver.quit()
            print("Appium driver stopped successfully.")
