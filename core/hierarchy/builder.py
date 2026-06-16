"""
Name: builder.py
Description: Transforms RawNode trees into SemanticNode trees by filtering noise and identifying clickable UI components.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from typing import List, Optional
from core.hierarchy._types import RawNode
from core.hierarchy.models import SemanticNode

class HierarchyBuilder:
    """
    Transforms a RawNode tree (from XML) into a SemanticNode tree.
    Filters out noise and groups elements into meaningful UI components.
    """

    IMPORTANT_ATTRIBUTES = {
        "class", "resource-id", "text", "content-desc",
        "clickable", "scrollable", "checkable", "checked",
        "enabled", "selected", "bounds"
    }

    def build(self, root: RawNode) -> SemanticNode:
        """
        Builds the semantic tree starting from a root RawNode.
        """
        screen = SemanticNode(node_type="screen")
        self._walk(raw=root, parent=screen)
        return screen
    
    def _is_scroll_container(self, node: RawNode) -> bool:
        """Determines if a RawNode represents a scrollable container."""
        if node.attributes.get("scrollable") == "true":
            return True

        tag = node.tag.lower()
        scroll_tags = ["scrollview", "nestedscrollview", "recyclerview", "listview"]
        return any(x in tag for x in scroll_tags)
    
    def _is_clickable_element(self, node: RawNode) -> bool:
        """Determines if a RawNode is a terminal clickable element (not a container)."""
        return node.attributes.get("clickable") == "true"
    
    def _extract_all_texts(self, node: RawNode) -> List[str]:
        """Recursively extracts all 'text' attributes from a node and its descendants."""
        texts: List[str] = []
        text = node.attributes.get("text")
        if text:
            texts.append(text)

        for child in node.children:
            texts.extend(self._extract_all_texts(child))
        return texts
    
    def _create_setting_item(self, node: RawNode) -> SemanticNode:
        """Creates a 'setting_item' SemanticNode based on visibility-heuristics."""
        texts = self._extract_all_texts(node)
        title = texts[0] if texts else "Unknown Item"
        summary = texts[1] if len(texts) > 1 else None
        
        return SemanticNode(
            node_type="setting_item",
            metadata={
                "title": title,
                "summary": summary,
                "resource_id": node.attributes.get("resource-id"),
                "clickable": True,
                "bounds": node.attributes.get("bounds"),
                "class": node.attributes.get("class"),
                "enabled": node.attributes.get("enabled") == "true"
            }
        )
    
    def _walk(self, raw: RawNode, parent: SemanticNode) -> None:
        """Recursive DFS walk to filter and transform the tree."""
        current_parent = parent

        if self._is_scroll_container(raw):
            scroll_node = SemanticNode(
                node_type="scroll_container",
                metadata={
                    "scrollable": True,
                    "resource_id": raw.attributes.get("resource-id")
                }
            )
            parent.children.append(scroll_node)
            current_parent = scroll_node
        elif self._is_clickable_element(raw):
            # If clickable, we wrap it as a setting item and stop recursion for its subtree
            item = self._create_setting_item(raw)
            parent.children.append(item)
            return

        for child in raw.children:
            self._walk(child, current_parent)
