from __future__ import annotations

from typing import Optional, List

from core.tree.node import NavigationNode


def flatten_navigation_nodes(node: NavigationNode) -> List[NavigationNode]:
    """Flatten navigation tree into list of all nodes.
    
    Args:
        node: Root NavigationNode to flatten
    
    Returns:
        Flat list of all nodes in tree
    """
    flat = [node]
    for child in node.children:
        flat.extend(flatten_navigation_nodes(child))
    return flat


def navigate_to_tree_dict(node: NavigationNode) -> dict:
    """Convert NavigationNode to dictionary for JSON serialization.
    
    Args:
        node: NavigationNode to convert
    
    Returns:
        Dictionary representation of the node
    """
    return {
        "tag": node.tag,
        "resource_id": node.resource_id,
        "text": node.text,
        "summary": node.summary,
        "clickable": node.clickable,
        "bounds": node.bounds,
        "depth": node.depth,
        "children": [navigate_to_tree_dict(child) for child in node.children],
    }


def extract_visible_items(tree: NavigationNode) -> dict[tuple[Optional[str], Optional[str]], NavigationNode]:
    """Extract all visible text and summary pairs with their nodes from tree.
    
    Args:
        tree: Root NavigationNode to extract items from
    
    Returns:
        Dictionary mapping (text, summary) tuples to their NavigationNode objects
    """
    items: dict[tuple[Optional[str], Optional[str]], NavigationNode] = {}
    for node in flatten_navigation_nodes(tree):
        if node.text or node.summary:
            key = (node.text, node.summary)
            if key not in items:
                items[key] = node
    return items


def merge_navigation_nodes(nodes_list: list[NavigationNode]) -> NavigationNode:
    """Merge multiple navigation nodes into a single parent RecyclerView node.
    
    Args:
        nodes_list: List of NavigationNode objects to merge
    
    Returns:
        A new NavigationNode with merged children, deduplicating by (text, summary)
    """
    merged_root = NavigationNode(
        tag="RecyclerView",
        resource_id="com.android.settings:id/recycler_view",
        text=None,
        summary=None,
        clickable=False,
        bounds=None,
        depth=0,
    )
    
    seen_items: set[tuple[Optional[str], Optional[str]]] = set()
    
    for node in nodes_list:
        item_key = (node.text, node.summary)
        if item_key not in seen_items:
            merged_root.add_child(node)
            seen_items.add(item_key)
    
    return merged_root
