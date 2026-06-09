from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, List, Tuple


@dataclass
class NavigationNode:
    """Represents a node in the navigation hierarchy.
    
    Attributes:
        tag: XML element tag name
        resource_id: Android resource-id attribute
        text: Text content of the element
        summary: Summary or content description
        clickable: Whether element is clickable
        bounds: Coordinate bounds as (x1, y1, x2, y2)
        depth: Depth in the tree hierarchy
        children: Child NavigationNode objects
    """
    tag: str
    resource_id: Optional[str] = None
    text: Optional[str] = None
    summary: Optional[str] = None
    clickable: bool = False
    bounds: Optional[Tuple[int, int, int, int]] = None
    depth: int = 0
    children: List["NavigationNode"] = field(default_factory=list)

    def add_child(self, child: "NavigationNode") -> None:
        """Add a child node to this node.
        
        Args:
            child: NavigationNode to add as child
        """
        self.children.append(child)
