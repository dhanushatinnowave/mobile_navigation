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
