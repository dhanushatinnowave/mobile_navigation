"""Utility package for mobile navigation helpers."""

from __future__ import annotations

# Re-export compatibility layers
from utils.appium_helpers import (
    swipe_up,
    scroll_text_to_top,
    find_scrollable_container,
    scroll_and_capture,
)
from utils.xml_helpers import (
    parse_bounds,
    find_scrollable_container as find_scrollable_container_xml,
    find_last_list_item_text,
    xpath_text_literal,
    create_default_xml_if_not_exists,
    save_tree_to_file,
)

__all__ = [
    # appium
    "swipe_up",
    "scroll_text_to_top",
    "find_scrollable_container",
    "scroll_and_capture",
    # xml
    "parse_bounds",
    "find_scrollable_container_xml",
    "find_last_list_item_text",
    "xpath_text_literal",
    "create_default_xml_if_not_exists",
    "save_tree_to_file",
]

