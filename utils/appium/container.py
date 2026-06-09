from __future__ import annotations

from selenium.webdriver.common.by import By
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
    from selenium.webdriver.remote.webelement import WebElement


def find_scrollable_container(driver: AppiumWebDriver, resource_id: str | None = None) -> WebElement:
    """Find scrollable container by resource_id or generic scrollable attribute.
    
    Args:
        driver: Appium WebDriver instance
        resource_id: Optional specific resource-id to match
    
    Returns:
        WebElement of scrollable container
    
    Raises:
        Exception: If no scrollable container found
    """
    try:
        if resource_id:
            elements: list[WebElement] = driver.find_elements(By.XPATH, f"//*[@resource-id='{resource_id}']")
            if elements:
                return elements[0]

        scrollable_elements: list[WebElement] = driver.find_elements(By.XPATH, "//*[@scrollable='true']")
        if scrollable_elements:
            return scrollable_elements[0]

        raise Exception("Scrollable container not found")
    except Exception:
        if resource_id:
            scrollable_elements = driver.find_elements(By.XPATH, "//*[@scrollable='true']")
            if scrollable_elements:
                return scrollable_elements[0]
        raise
