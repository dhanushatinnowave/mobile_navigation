"""
Name: scroll.py
Description: Utility functions for Appium screen interactions, including swiping, scrolling to top, and unique node extraction.
Used by: main.py, core/navigation/ordered_explorer.py
"""

import re
import time
from typing import Tuple, List, Set, Optional, Dict
import xml.etree.ElementTree as ET

from _types.types import Driver

TOP_THRESHOLD = 150
MAX_ANCHOR_ATTEMPTS = 10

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

def parse_bounds(bounds_str: str) -> Tuple[int, int, int, int]:
    """Parses Android layout bounds string '[x1,y1][x2,y2]' into a tuple of ints."""
    values = list(map(int, re.findall(r"\d+", bounds_str)))
    return (values[0], values[1], values[2], values[3])

def extract_unique_nodes(xml_content: str, seen_keys: Set[str]) -> List[Dict]:
    """Extracts unique nodes from XML that have not been seen before, based on text/res-id."""
    root = ET.fromstring(xml_content)
    new_nodes = []
    
    for node in root.iter():
        text = node.attrib.get("text")
        res_id = node.attrib.get("resource-id")
        key = f"{text}_{res_id}"
        
        if (text or res_id) and key not in seen_keys:
            seen_keys.add(key)
            new_nodes.append({
                "text": text,
                "resource_id": res_id,
                "bounds": node.attrib.get("bounds")
            })
    return new_nodes

def get_last_visible_anchor(xml_content: str) -> Optional[Dict]:
    """Finds the last meaningful visible node to use as a scroll anchor."""
    root = ET.fromstring(xml_content)
    meaningful_nodes = []
    
    for node in root.iter():
        text = node.attrib.get("text")
        if text and len(text) > 2:
            meaningful_nodes.append({
                "text": text,
                "bounds": node.attrib.get("bounds")
            })
            
    return meaningful_nodes[-1] if meaningful_nodes else None

def scroll_using_anchor(driver: Driver, anchor: Dict) -> None:
    """Scrolls the screen specifically to bring the anchor node into a better position."""
    # Simple swipe up to advance content when an anchor (like a visible item) is reached
    swipe_up(driver)
    time.sleep(1)
