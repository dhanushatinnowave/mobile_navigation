import time

from selenium.webdriver.common.by import By

from utils.xml_helpers import parse_bounds


def swipe_up(driver, duration_ms: int = 300) -> None:
    size = driver.get_window_size()
    x = size["width"] // 2
    start_y = int(size["height"] * 0.75)
    end_y = int(size["height"] * 0.25)

    driver.swipe(x, start_y, x, end_y, duration_ms)


def find_scrollable_container(driver):
    try:
        return driver.find_element(By.XPATH, "//*[@resource-id='com.android.settings:id/main_content_scrollable_container']")
    except Exception:
        return driver.find_element(By.XPATH, "//*[@scrollable='true']")


def scroll_text_to_top(driver, text: str, max_swipes: int = 10) -> bool:
    target_xpath = f"//*[@text={xpath_text_literal(text)}]"
    container = find_scrollable_container(driver)
    container_top = parse_bounds(container.get_attribute("bounds"))[1]

    previous_top = None
    for swipe_count in range(max_swipes):
        try:
            target_element = driver.find_element(By.XPATH, target_xpath)
        except Exception:
            return False

        target_top = parse_bounds(target_element.get_attribute("bounds"))[1]
        if target_top <= container_top + 10:
            return True

        if previous_top is not None and target_top >= previous_top:
            return False

        previous_top = target_top
        swipe_up(driver)
        time.sleep(1)

    return False


def xpath_text_literal(text: str) -> str:
    if "'" not in text:
        return f"'{text}'"
    if '"' not in text:
        return f'"{text}"'

    parts = text.split("'")
    quoted = []
    for i, part in enumerate(parts):
        if part:
            quoted.append(f"'{part}'")
        if i != len(parts) - 1:
            quoted.append('"' + "'" + '"')
    return "concat(" + ", ".join(quoted) + ")"
