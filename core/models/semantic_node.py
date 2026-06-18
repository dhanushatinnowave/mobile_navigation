"""
Name: semantic_node.py
Description: Runtime semantic node representation for navigation.
            Contains all fields needed for runtime navigation (bounds, resource_id, etc).
            These fields should NOT be persisted to JSON.
Used by: core/hierarchy/builder.py, core/navigation/ordered_explorer.py, core/factory/node_factory.py
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class SemanticNode:
    """
    Runtime representation of a UI component with full metadata for navigation.
    
    Fields:
    - node_type: Type of component (setting_item, screen, scroll_container, etc)
    - title: Primary label/text of the component
    - summary: Description/subtitle (for setting items)
    - children: Child nodes
    
    Runtime-only fields (NOT persisted):
    - bounds: Android UI bounds string "[x1,y1][x2,y2]"
    - resource_id: Android resource identifier
    - class_name: Android view class
    - clickable: Whether the element is clickable
    - enabled: Whether the element is enabled
    """
    
    node_type: str
    title: Optional[str] = None
    summary: Optional[str] = None
    children: List[SemanticNode] = field(default_factory=list)
    
    # Runtime-only fields (stripped during persistence)
    bounds: Optional[str] = None
    resource_id: Optional[str] = None
    class_name: Optional[str] = None
    clickable: bool = False
    enabled: bool = True
