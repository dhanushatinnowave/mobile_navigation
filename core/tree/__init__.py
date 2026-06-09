from __future__ import annotations

from core.tree.node import NavigationNode
from core.tree.builder import build_navigation_tree
from core.tree.utils import flatten_navigation_nodes, navigate_to_tree_dict, extract_visible_items, merge_navigation_nodes
from core.display import print_navigation_tree
from core.xml_parser import load_xml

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
