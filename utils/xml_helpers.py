"""
Compatibility layer for xml_helpers module.
All functionality has been moved to utils.xml submodule.
This file re-exports for backward compatibility.
"""

from __future__ import annotations

from utils.xml import (
    parse_bounds,
    find_scrollable_container,
    find_last_list_item_text,
    xpath_text_literal,
    create_default_xml_if_not_exists,
    save_tree_to_file,
)

__all__ = [
    "parse_bounds",
    "find_scrollable_container",
    "find_last_list_item_text",
    "xpath_text_literal",
    "create_default_xml_if_not_exists",
    "save_tree_to_file",
]

