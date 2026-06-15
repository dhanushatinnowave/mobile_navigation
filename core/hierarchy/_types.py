from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional, Dict, List, TypeAlias

@dataclass
class RawNode:
    node_id: str
    tag: str
    attributes: Dict[str, str]
    parent_id: Optional[str] = None
    children: List[RawNode] = field(default_factory=list)

@dataclass
class SemanticNode:
    node_type: str
    metadata: Dict[str, any] = field(default_factory=dict)
    children: List[SemanticNode] = field(default_factory=list)

RawTree: TypeAlias = RawNode
SemanticTree: TypeAlias = SemanticNode
