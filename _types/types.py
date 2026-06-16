"""
Name: types.py
Description: Centralized type aliases and interfaces for Appium objects and XML structures.
Used by: Throughout the project for consistent type hinting.
"""

from typing import TypeAlias, TYPE_CHECKING
from appium.webdriver.webdriver import WebDriver
from appium.webdriver.webelement import WebElement

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumDriver
    from appium.webdriver.webelement import WebElement as AppiumElement
else:
    AppiumDriver = WebDriver
    AppiumElement = WebElement

Driver: TypeAlias = AppiumDriver
Element: TypeAlias = AppiumElement
XMLString: TypeAlias = str
