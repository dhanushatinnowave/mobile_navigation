"""
Compatibility layer for xml_parser module.
All functionality has been moved to core.tree and core.display modules.
This file re-exports for backward compatibility.
"""

from __future__ import annotations

from core.tree import (
    NavigationNode,
    build_navigation_tree,
    flatten_navigation_nodes,
    navigate_to_tree_dict,
    extract_visible_items,
    merge_navigation_nodes,
    load_xml,
)
from core.display import print_navigation_tree

__all__ = [
    "NavigationNode",
    "build_navigation_tree",
    "flatten_navigation_nodes",
    "navigate_to_tree_dict",
    "extract_visible_items",
    "merge_navigation_nodes",
    "print_navigation_tree",
    "load_xml",
]

