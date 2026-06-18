"""
Name: _types.py
Description: Data models for UI hierarchy representation at the XML parsing level.
Used by: core/hierarchy/parser.py

DEPRECATED: SemanticNode has been moved to core/models/semantic_node.py
This file now only contains RawNode for XML parsing.
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Dict, List, TypeAlias

@dataclass
class RawNode:
    """Internal representation of raw XML nodes."""
    node_id: str
    tag: str
    attributes: Dict[str, str]
    parent_id: Optional[str] = None
    children: List[RawNode] = field(default_factory=list)

RawTree: TypeAlias = RawNode
