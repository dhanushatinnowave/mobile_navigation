import re
import time
import xml.etree.ElementTree as ET

from appium.webdriver.common.appiumby import AppiumBy


TOP_THRESHOLD = 150
MAX_ANCHOR_ATTEMPTS = 10


def swipe_up(
    driver,
):

    size = driver.get_window_size()

    width = size["width"]
    height = size["height"]

    start_x = width // 2
    start_y = int(height * 0.70)

    end_x = width // 2
    end_y = int(height * 0.30)

    driver.swipe(
        start_x,
        start_y,
        end_x,
        end_y,
        600,
    )


def swipe_down(
    driver,
):
    """Swipe from top to bottom."""
    size = driver.get_window_size()
    width = size["width"]
    height = size["height"]

    start_x = width // 2
    start_y = int(height * 0.30)
    end_x = width // 2
    end_y = int(height * 0.70)

    driver.swipe(
        start_x,
        start_y,
        end_x,
        end_y,
        600,
    )


def swipe_to_top(
    driver,
    max_swipes=10
):
    """Keep swiping down until the top of the list is reached."""
    last_xml = ""
    for _ in range(max_swipes):
        current_xml = driver.page_source
        if current_xml == last_xml:
            break
        last_xml = current_xml
        swipe_down(driver)
        time.sleep(0.5)


def _parse_bounds(
    bounds,
):

    values = list(
        map(
            int,
            re.findall(
                r"\d+",
                bounds,
            ),
        )
    )

    return (
        values[0],
        values[1],
        values[2],
        values[3],
    )


def _is_meaningful_node(
    node,
):

    text = (
        node.attrib.get(
            "text",
            "",
        )
        .strip()
    )

    resource_id = (
        node.attrib.get(
            "resource-id",
            "",
        )
        .strip()
    )

    if not text:
        return False

    if (
        resource_id.endswith(
            "summary"
        )
    ):
        return False

    return True


def get_last_visible_anchor(
    xml,
):

    root = ET.fromstring(xml)

    candidates = []

    for node in root.iter():

        if not _is_meaningful_node(
            node
        ):
            continue

        bounds = node.attrib.get(
            "bounds"
        )

        if not bounds:
            continue

        (
            _,
            top,
            _,
            bottom,
        ) = _parse_bounds(
            bounds
        )

        candidates.append(
            {
                "class": node.attrib.get(
                    "class",
                    "",
                ),
                "text": node.attrib.get(
                    "text",
                    "",
                ),
                "resource_id": node.attrib.get(
                    "resource-id",
                    "",
                ),
                "top": top,
                "bottom": bottom,
            }
        )

    if not candidates:
        return None

    candidates.sort(
        key=lambda x: x["bottom"]
    )

    return candidates[-1]


def find_anchor_element(
    driver,
    anchor,
):

    resource_id = anchor.get(
        "resource_id",
        ""
    )

    text = anchor.get(
        "text",
        ""
    )

    if resource_id and text:

        xpath = (
            f"//*[@resource-id='{resource_id}' "
            f"and @text='{text}']"
        )

        matches = driver.find_elements(
            AppiumBy.XPATH,
            xpath,
        )

        if matches:
            return matches[0]

    if text:

        xpath = (
            f"//*[@text='{text}']"
        )

        matches = driver.find_elements(
            AppiumBy.XPATH,
            xpath,
        )

        if matches:
            return matches[0]

    return None


def scroll_using_anchor(
    driver,
    anchor,
):

    element = find_anchor_element(
        driver,
        anchor,
    )

    if element is None:
        return False

    previous_y = (
        element.location["y"]
    )

    for _ in range(
        MAX_ANCHOR_ATTEMPTS
    ):

        swipe_up(driver)

        time.sleep(0.8)

        element = (
            find_anchor_element(
                driver,
                anchor,
            )
        )

        if element is None:
            return True

        current_y = (
            element.location["y"]
        )

        if (
            current_y
            <= TOP_THRESHOLD
        ):
            return True

        if abs(
            previous_y
            - current_y
        ) < 10:
            return False

        previous_y = (
            current_y
        )

    return True


def extract_unique_nodes(
    xml,
    known_nodes,
):

    root = ET.fromstring(xml)

    new_nodes = []

    for node in root.iter():

        key = (
            node.attrib.get(
                "class",
                "",
            ),
            node.attrib.get(
                "resource-id",
                "",
            ),
            node.attrib.get(
                "text",
                "",
            ),
            node.attrib.get(
                "content-desc",
                "",
            ),
        )

        if key in known_nodes:
            continue

        known_nodes.add(
            key
        )

        new_nodes.append(
            {
                "class": key[0],
                "resource-id": key[1],
                "text": key[2],
                "content-desc": key[3],
                "attributes": dict(
                    node.attrib
                ),
            }
        )

    return new_nodes