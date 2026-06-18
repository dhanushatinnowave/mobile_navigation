"""
Name: node_factory.py
Description: Centralized factory for creating SemanticNode instances.
            Ensures consistent node creation across the codebase.
            Replaces scattered hardcoded metadata dictionaries.
Used by: core/hierarchy/builder.py, main.py, core/navigation/ordered_explorer.py
"""

from typing import Optional
from core.models.semantic_node import SemanticNode


class NodeFactory:
    """
    Factory for creating SemanticNode instances with consistent structure.
    
    Benefits:
    - Single source of truth for node creation
    - Ensures all nodes have required fields
    - Easy to extend with new node types
    - Replaces scattered metadata dictionaries
    """
    
    @staticmethod
    def create_setting(
        title: str,
        summary: Optional[str] = None,
        resource_id: Optional[str] = None,
        bounds: Optional[str] = None,
        class_name: Optional[str] = None
    ) -> SemanticNode:
        """
        Creates a setting_item node (clickable UI element in settings).
        
        Args:
            title: Primary label of the setting
            summary: Optional description/subtitle
            resource_id: Android resource ID
            bounds: Android UI bounds string
            class_name: Android view class name
        
        Returns:
            SemanticNode of type 'setting_item'
        """
        return SemanticNode(
            node_type="setting_item",
            title=title,
            summary=summary,
            bounds=bounds,
            resource_id=resource_id,
            class_name=class_name,
            clickable=True,
            enabled=True,
            children=[]
        )
    
    @staticmethod
    def create_screen(
        title: str = "screen",
        children: Optional[list] = None
    ) -> SemanticNode:
        """
        Creates a screen node (root of a UI hierarchy).
        
        Args:
            title: Screen name/identifier
            children: Optional initial children
        
        Returns:
            SemanticNode of type 'screen'
        """
        return SemanticNode(
            node_type="screen",
            title=title,
            summary=None,
            children=children or [],
            clickable=False,
            enabled=True
        )
    
    @staticmethod
    def create_scroll_container(
        resource_id: Optional[str] = None
    ) -> SemanticNode:
        """
        Creates a scroll_container node (scrollable UI element).
        
        Args:
            resource_id: Android resource ID
        
        Returns:
            SemanticNode of type 'scroll_container'
        """
        return SemanticNode(
            node_type="scroll_container",
            title=None,
            summary=None,
            bounds=None,
            resource_id=resource_id,
            children=[]
        )
    
    @staticmethod
    def create_header(title: Optional[str] = None) -> SemanticNode:
        """
        Creates a header node (section header).
        
        Args:
            title: Header text
        
        Returns:
            SemanticNode of type 'header'
        """
        return SemanticNode(
            node_type="header",
            title=title,
            summary=None,
            children=[]
        )
    
    @staticmethod
    def create_section(
        title: Optional[str] = None,
        children: Optional[list] = None
    ) -> SemanticNode:
        """
        Creates a section node (grouping of related items).
        
        Args:
            title: Optional section name
            children: Optional initial children
        
        Returns:
            SemanticNode of type 'section'
        """
        return SemanticNode(
            node_type="section",
            title=title,
            summary=None,
            children=children or []
        )
