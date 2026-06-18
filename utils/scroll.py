"""
Name: scroll.py
Description: Utility functions for Appium screen interactions, including swiping and scrolling to top.
Used by: main.py, core/navigation/ordered_explorer.py
"""

import time
from _types.types import Driver

TOP_THRESHOLD = 150


def swipe_up(driver: Driver) -> None:
    """Performs a vertical swipe from bottom to top (scrolling down)."""
    size = driver.get_window_size()
    width = size["width"]
    height = size["height"]

    start_x = width // 2
    start_y = int(height * 0.70)
    end_x = width // 2
    end_y = int(height * 0.30)

    driver.swipe(start_x, start_y, end_x, end_y, 600)


def swipe_down(driver: Driver) -> None:
    """Performs a vertical swipe from top to bottom (scrolling up)."""
    size = driver.get_window_size()
    width = size["width"]
    height = size["height"]

    start_x = width // 2
    start_y = int(height * 0.30)
    end_x = width // 2
    end_y = int(height * 0.70)

    driver.swipe(start_x, start_y, end_x, end_y, 600)


def swipe_to_top(driver: Driver, max_swipes: int = 10) -> None:
    """Continually swipes down until the top of the content is reached."""
    last_xml = ""
    for _ in range(max_swipes):
        current_xml = driver.page_source
        if current_xml == last_xml:
            break
        last_xml = current_xml
        swipe_down(driver)
        time.sleep(0.5)
