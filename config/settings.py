"""
Name: settings.py
Description: Configuration management using Pydantic for Appium capabilities and server connectivity.
Used by: core/driver/appium_manager.py
"""

from pydantic_settings import BaseSettings

class AppiumSettings(BaseSettings):
    """Appium configuration settings."""
    SERVER_URL: str = "http://127.0.0.1:4723"
    PLATFORM_NAME: str = "Android"
    AUTOMATION_NAME: str = "UiAutomator2"
    DEVICE_NAME: str = "emulator-5554"
    PLATFORM_VERSION: str = "16"
    APP_PACKAGE: str = "com.android.settings"
    APP_ACTIVITY: str = ".Settings"

settings = AppiumSettings()
