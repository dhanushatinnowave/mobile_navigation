"""
Name: tree_walker.py
Description: Centralized tree traversal utilities for SemanticNode trees.
            Eliminates duplicate recursive code scattered throughout the codebase.
Used by: main.py, core/navigation/ordered_explorer.py, core/traversal/tree_visitor.py
"""

from typing import Callable, List, Optional
from core.models.semantic_node import SemanticNode


class TreeWalker:
    """
    Provides reusable tree traversal operations on SemanticNode trees.
    
    Replaces:
    - _get_all_setting_items() in main.py
    - _get_ordered_items() in ordered_explorer.py
    - Any other recursive tree walking logic
    
    All traversal logic is centralized here for DRY principle.
    """
    
    @staticmethod
    def find_nodes(
        root: SemanticNode,
        predicate: Callable[[SemanticNode], bool]
    ) -> List[SemanticNode]:
        """
        Find all nodes matching a predicate (filter function).
        
        Args:
            root: Root node to start traversal from
            predicate: Function(SemanticNode) -> bool to filter nodes
        
        Returns:
            List of nodes where predicate(node) == True, in DFS order
        
        Example:
            # Find all setting_item nodes
            items = TreeWalker.find_nodes(
                root=tree,
                predicate=lambda n: n.node_type == "setting_item"
            )
            
            # Find nodes with non-empty title
            titled = TreeWalker.find_nodes(
                root=tree,
                predicate=lambda n: n.title and n.title.strip()
            )
        """
        result: List[SemanticNode] = []
        
        def _dfs(node: SemanticNode) -> None:
            if predicate(node):
                result.append(node)
            for child in node.children:
                _dfs(child)
        
        _dfs(root)
        return result
    
    @staticmethod
    def flatten(root: SemanticNode) -> List[SemanticNode]:
        """
        Flatten tree into a list of all nodes (DFS order).
        
        Args:
            root: Root node to flatten from
        
        Returns:
            List of all nodes in the tree (DFS order)
        
        Example:
            all_nodes = TreeWalker.flatten(tree)
            print(f"Total nodes: {len(all_nodes)}")
        """
        return TreeWalker.find_nodes(root, predicate=lambda _: True)
    
    @staticmethod
    def filter_nodes(
        root: SemanticNode,
        predicate: Callable[[SemanticNode], bool]
    ) -> SemanticNode:
        """
        Create a new tree containing only nodes matching the predicate.
        
        Args:
            root: Root node to filter from
            predicate: Function(SemanticNode) -> bool
        
        Returns:
            New tree with only matching nodes
        
        Example:
            # Filter out empty nodes
            clean_tree = TreeWalker.filter_nodes(
                root=tree,
                predicate=lambda n: not n.title or n.title.strip()
            )
        """
        if not predicate(root):
            return None
        
        filtered_children = []
        for child in root.children:
            filtered_child = TreeWalker.filter_nodes(child, predicate)
            if filtered_child is not None:
                filtered_children.append(filtered_child)
        
        new_node = SemanticNode(
            node_type=root.node_type,
            title=root.title,
            summary=root.summary,
            children=filtered_children,
            bounds=root.bounds,
            resource_id=root.resource_id,
            class_name=root.class_name,
            clickable=root.clickable,
            enabled=root.enabled
        )
        return new_node
    
    @staticmethod
    def walk(
        root: SemanticNode,
        visitor: Callable[[SemanticNode], None]
    ) -> None:
        """
        Traverse tree and apply a visitor function to each node.
        
        Args:
            root: Root node to traverse from
            visitor: Function(SemanticNode) -> None called for each node
        
        Example:
            # Print all titles
            TreeWalker.walk(
                root=tree,
                visitor=lambda n: print(f"{n.node_type}: {n.title}")
            )
            
            # Count nodes by type
            type_counts = {}
            def counter(n):
                t = n.node_type
                type_counts[t] = type_counts.get(t, 0) + 1
            TreeWalker.walk(tree, counter)
        """
        def _dfs(node: SemanticNode) -> None:
            visitor(node)
            for child in node.children:
                _dfs(child)
        
        _dfs(root)
    
    @staticmethod
    def get_depth(root: SemanticNode) -> int:
        """
        Calculate the maximum depth of the tree.
        
        Args:
            root: Root node
        
        Returns:
            Maximum depth (root is depth 1)
        
        Example:
            depth = TreeWalker.get_depth(tree)
            print(f"Tree depth: {depth}")
        """
        if not root.children:
            return 1
        return 1 + max(TreeWalker.get_depth(child) for child in root.children)
    
    @staticmethod
    def count_nodes(root: SemanticNode) -> int:
        """
        Count total nodes in tree.
        
        Args:
            root: Root node
        
        Returns:
            Total node count
        """
        return len(TreeWalker.flatten(root))
    
    @staticmethod
    def count_by_type(root: SemanticNode) -> dict:
        """
        Count nodes grouped by node_type.
        
        Args:
            root: Root node
        
        Returns:
            Dictionary mapping node_type -> count
        
        Example:
            counts = TreeWalker.count_by_type(tree)
            print(f"Setting items: {counts.get('setting_item', 0)}")
        """
        counts: dict = {}
        
        def counter(node: SemanticNode) -> None:
            t = node.node_type
            counts[t] = counts.get(t, 0) + 1
        
        TreeWalker.walk(root, counter)
        return counts
