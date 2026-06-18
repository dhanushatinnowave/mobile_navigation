"""
Name: builder.py
Description: Transforms RawNode trees into SemanticNode trees by filtering noise and identifying clickable UI components.
            Uses NodeFactory for consistent node creation.
            Filters out empty and meaningless nodes.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from typing import List, Optional
from core.hierarchy._types import RawNode
from core.models.semantic_node import SemanticNode
from core.factory.node_factory import NodeFactory


class HierarchyBuilder:
    """
    Transforms a RawNode tree (from XML) into a SemanticNode tree.
    
    Key features:
    - Filters out noise and empty nodes
    - Uses NodeFactory for consistent creation
    - Eliminates "Unknown Item" nodes
    - Identifies semantically meaningful UI components
    """

    IMPORTANT_ATTRIBUTES = {
        "class", "resource-id", "text", "content-desc",
        "clickable", "scrollable", "checkable", "checked",
        "enabled", "selected", "bounds"
    }

    def build(self, root: RawNode) -> SemanticNode:
        """
        Builds the semantic tree starting from a root RawNode.
        
        Returns a SemanticNode (runtime format with full metadata).
        """
        screen = NodeFactory.create_screen(title="screen")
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
    
    def _should_create_node(self, title: Optional[str]) -> bool:
        """
        Determine if a node with this title should be created.
        
        Filters out:
        - Empty/whitespace titles
        - "Unknown Item" placeholder nodes
        - "Unknown" generic fallback
        
        Returns:
            True if node should be created, False if it's noise
        """
        if not title or not title.strip():
            return False
        if title == "Unknown Item":
            return False
        if title == "Unknown":
            return False
        return True
    
    def _create_setting_item(self, node: RawNode) -> Optional[SemanticNode]:
        """
        Creates a 'setting_item' SemanticNode if title is meaningful.
        
        Returns None if the extracted title is empty/meaningless.
        """
        texts = self._extract_all_texts(node)
        title = texts[0] if texts else None
        
        # Filter out meaningless nodes early
        if not self._should_create_node(title):
            return None
        
        summary = texts[1] if len(texts) > 1 else None
        
        # Use NodeFactory for consistent creation
        return NodeFactory.create_setting(
            title=title,
            summary=summary,
            resource_id=node.attributes.get("resource-id"),
            bounds=node.attributes.get("bounds"),
            class_name=node.attributes.get("class")
        )
    
    def _walk(self, raw: RawNode, parent: SemanticNode) -> None:
        """
        Recursive DFS walk to filter and transform the tree.
        
        Skips meaningless nodes and uses NodeFactory for creation.
        """
        current_parent = parent

        if self._is_scroll_container(raw):
            # Use NodeFactory for consistent creation
            scroll_node = NodeFactory.create_scroll_container(
                resource_id=raw.attributes.get("resource-id")
            )
            parent.children.append(scroll_node)
            current_parent = scroll_node
        elif self._is_clickable_element(raw):
            # If clickable, wrap as a setting item and stop recursion
            item = self._create_setting_item(raw)
            if item is not None:  # Only add if meaningful
                parent.children.append(item)
            return

        for child in raw.children:
            self._walk(child, current_parent)
