from __future__ import annotations

import time

from selenium.webdriver.common.by import By
from typing import TYPE_CHECKING

from utils.xml_helpers import parse_bounds, xpath_text_literal

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
    from selenium.webdriver.remote.webelement import WebElement


def swipe_up(driver: AppiumWebDriver, resource_id: str | None = None, duration_ms: int = 300) -> None:
    """Swipe up on an element or general screen area.
    
    Args:
        driver: Appium WebDriver instance
        resource_id: Optional resource-id of element to swipe on. If None, swipes middle of screen.
        duration_ms: Duration of swipe in milliseconds
    """
    try:
        if resource_id:
            element: WebElement = driver.find_element(By.ID, resource_id)
            element_location: dict[str, int] = element.location
            element_size: dict[str, int] = element.size
            start_x = element_location['x'] + element_size['width'] // 2
            start_y = element_location['y'] + element_size['height'] // 2
        else:
            # Default to middle of screen
            window_size: dict[str, int] = driver.get_window_size()
            start_x = window_size['width'] // 2
            start_y = window_size['height'] // 2
        
        end_x = start_x
        end_y = 100  # Near top of the screen
        driver.swipe(start_x, start_y, end_x, end_y, duration_ms)

    except Exception as e:
        print(f"Error during swipe: {e}")
    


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


def scroll_text_to_top(
    driver: AppiumWebDriver,
    text: str,
    container_resource_id: str | None = None,
    max_swipes: int = 10,
) -> bool:
    """Scroll text element to top of scrollable container.
    
    Args:
        driver: Appium WebDriver instance
        text: Text to search for and scroll to top
        container_resource_id: Optional resource-id of scrollable container
        max_swipes: Maximum number of swipes to attempt
    
    Returns:
        True if text scrolled to top, False otherwise
    """
    target_xpath = f"//*[@text={xpath_text_literal(text)}]"
    container = find_scrollable_container(driver, resource_id=container_resource_id)
    container_top = parse_bounds(container.get_attribute("bounds"))[1]

    previous_top: int | None = None
    for swipe_count in range(max_swipes):
        try:
            target_element: WebElement = driver.find_element(By.XPATH, target_xpath)
        except Exception:
            return False

        target_top = parse_bounds(target_element.get_attribute("bounds"))[1]
        if target_top <= container_top + 10:
            return True

        if previous_top is not None and target_top >= previous_top:
            return False

        previous_top = target_top
        swipe_up(driver, resource_id=container_resource_id)
        time.sleep(1)

    return False

