from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.tree.node import NavigationNode


def print_navigation_tree(node: NavigationNode, indent: int = 0) -> None:
    """Print navigation tree structure to console.
    
    Args:
        node: Root NavigationNode to print
        indent: Current indentation level
    """
    prefix = "  " * indent
    node_id = f" [{node.resource_id}]" if node.resource_id else ""
    node_text = f" text='{node.text}'" if node.text else ""
    node_summary = f" summary='{node.summary}'" if node.summary else ""
    node_click = " clickable" if node.clickable else ""
    node_bounds = f" bounds={node.bounds}" if node.bounds else ""
    print(f"{prefix}- {node.tag}{node_id}{node_text}{node_summary}{node_click}{node_bounds}")
    for child in node.children:
        print_navigation_tree(child, indent + 1)
