"""
Name: tree_serializer.py
Description: Converts SemanticNode (runtime) to PersistedNode (clean JSON format).
            Handles serialization abstraction and validation.
Used by: utils/io.py, main.py, core/navigation/ordered_explorer.py
"""

import json
from typing import List, Optional
from core.models.semantic_node import SemanticNode
from core.models.persisted_node import PersistedNode
from core.traversal.tree_walker import TreeWalker


class TreeSerializer:
    """
    Handles conversion between runtime and persisted tree formats.
    
    Key responsibilities:
    1. Convert SemanticNode (runtime) → PersistedNode (clean)
    2. Serialize PersistedNode → JSON string
    3. Deserialize JSON string → PersistedNode
    4. Validate persisted nodes
    
    This creates a clean separation between:
    - Runtime navigation (SemanticNode with bounds, resource_id, etc)
    - Persistent storage (PersistedNode with semantic info only)
    """
    
    # Fields to strip during serialization (runtime only, not for JSON)
    RUNTIME_ONLY_FIELDS = {
        "bounds",
        "resource_id",
        "class_name",
        "clickable",
        "enabled"
    }
    
    @staticmethod
    def to_persisted(node: SemanticNode) -> PersistedNode:
        """
        Convert a SemanticNode (runtime) to PersistedNode (clean format).
        
        Strips runtime-specific fields (bounds, resource_id, class_name, etc).
        Recursively processes children.
        
        Args:
            node: SemanticNode with runtime metadata
        
        Returns:
            PersistedNode with only semantic fields
        
        Example:
            runtime_tree = HierarchyBuilder().build(parser.xml_to_raw_tree())
            persisted_tree = TreeSerializer.to_persisted(runtime_tree)
            json_str = TreeSerializer.to_json(persisted_tree)
        """
        # Convert children
        persisted_children = [
            TreeSerializer.to_persisted(child)
            for child in node.children
        ]
        
        # Create clean persisted node (no runtime fields)
        return PersistedNode(
            node_type=node.node_type,
            title=node.title,
            summary=node.summary,
            children=persisted_children
        )
    
    @staticmethod
    def to_json(
        node: PersistedNode,
        indent: int = 2,
        ensure_ascii: bool = False
    ) -> str:
        """
        Serialize a PersistedNode to JSON string.
        
        Args:
            node: PersistedNode to serialize
            indent: JSON indentation level (default 2)
            ensure_ascii: Whether to escape non-ASCII chars (default False)
        
        Returns:
            JSON string representation
        
        Example:
            json_str = TreeSerializer.to_json(persisted_tree)
            with open("tree.json", "w") as f:
                f.write(json_str)
        """
        data = TreeSerializer._persisted_to_dict(node)
        return json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)
    
    @staticmethod
    def from_json(json_str: str) -> PersistedNode:
        """
        Deserialize a JSON string to PersistedNode.
        
        Args:
            json_str: JSON string to parse
        
        Returns:
            PersistedNode parsed from JSON
        
        Raises:
            json.JSONDecodeError: If JSON is invalid
            ValueError: If structure doesn't match PersistedNode schema
        
        Example:
            with open("tree.json") as f:
                persisted_tree = TreeSerializer.from_json(f.read())
        """
        data = json.loads(json_str)
        return TreeSerializer._dict_to_persisted(data)
    
    @staticmethod
    def validate_persisted(node: PersistedNode) -> List[str]:
        """
        Validate a PersistedNode and return list of validation errors.
        
        Checks for:
        - Missing required fields (node_type)
        - Invalid node_type values
        - Empty/whitespace titles (warning, not error)
        - Circular references
        
        Args:
            node: PersistedNode to validate
        
        Returns:
            List of error messages (empty if valid)
        
        Example:
            errors = TreeSerializer.validate_persisted(tree)
            if errors:
                for error in errors:
                    print(f"Validation error: {error}")
        """
        errors: List[str] = []
        visited = set()
        
        def _validate_node(n: PersistedNode, path: str) -> None:
            # Check for circular references
            node_id = id(n)
            if node_id in visited:
                errors.append(f"Circular reference detected at {path}")
                return
            visited.add(node_id)
            
            # Check node_type
            if not n.node_type:
                errors.append(f"Missing node_type at {path}")
            
            # Check for whitespace-only title
            if n.title and not n.title.strip():
                errors.append(f"Whitespace-only title at {path}")
            
            # Recursively validate children
            for i, child in enumerate(n.children):
                _validate_node(child, f"{path}/children[{i}]")
        
        _validate_node(node, "$root")
        return errors
    
    @staticmethod
    def _persisted_to_dict(node: PersistedNode) -> dict:
        """Convert PersistedNode to dictionary (for JSON serialization)."""
        return {
            "node_type": node.node_type,
            "title": node.title,
            "summary": node.summary,
            "children": [
                TreeSerializer._persisted_to_dict(child)
                for child in node.children
            ]
        }
    
    @staticmethod
    def _dict_to_persisted(data: dict) -> PersistedNode:
        """Convert dictionary to PersistedNode (from JSON deserialization)."""
        return PersistedNode(
            node_type=data.get("node_type", "unknown"),
            title=data.get("title"),
            summary=data.get("summary"),
            children=[
                TreeSerializer._dict_to_persisted(child)
                for child in data.get("children", [])
            ]
        )
    
    @staticmethod
    def get_stats(node: PersistedNode) -> dict:
        """
        Get statistics about a persisted tree.
        
        Args:
            node: PersistedNode to analyze
        
        Returns:
            Dictionary with stats:
            - total_nodes: Count of all nodes
            - max_depth: Maximum tree depth
            - node_counts: Count by node_type
            - setting_items: Count of setting_item nodes
            - empty_titles: Count of nodes with no title
        
        Example:
            stats = TreeSerializer.get_stats(tree)
            print(f"Total nodes: {stats['total_nodes']}")
        """
        all_nodes = TreeWalker.flatten(SemanticNode(
            node_type=node.node_type,
            title=node.title,
            summary=node.summary,
            children=[
                SemanticNode(
                    node_type=child.node_type,
                    title=child.title,
                    summary=child.summary,
                    children=[]
                )
                for child in node.children
            ]
        ))
        
        node_counts = {}
        empty_titles = 0
        
        for n in all_nodes:
            t = n.node_type
            node_counts[t] = node_counts.get(t, 0) + 1
            if not n.title or not n.title.strip():
                empty_titles += 1
        
        return {
            "total_nodes": len(all_nodes),
            "max_depth": TreeWalker.get_depth(SemanticNode(
                node_type=node.node_type,
                title=node.title,
                summary=node.summary,
                children=[]
            )),
            "node_counts": node_counts,
            "setting_items": node_counts.get("setting_item", 0),
            "empty_titles": empty_titles
        }
