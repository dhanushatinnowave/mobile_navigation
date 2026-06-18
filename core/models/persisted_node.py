"""
Name: persisted_node.py
Description: Clean persistence model for JSON serialization.
            Contains only semantic/meaningful fields, no runtime/UI metadata.
            This is what gets saved to disk and sent to LLMs.
Used by: core/serialization/tree_serializer.py, utils/io.py
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class PersistedNode:
    """
    Persistence-friendly representation of a UI component.
    
    Contains ONLY fields meaningful for semantic understanding:
    - node_type: Type of component
    - title: Primary label
    - summary: Description
    - children: Nested items
    
    Does NOT contain:
    - bounds, resource_id, class_name, clickable, enabled
    - Any Android/UI implementation details
    
    This format is ideal for:
    - JSON storage (compact, clean)
    - LLM consumption (semantic meaning only)
    - Cross-platform reasoning (no Android specifics)
    """
    
    node_type: str
    title: Optional[str] = None
    summary: Optional[str] = None
    children: List[PersistedNode] = field(default_factory=list)
