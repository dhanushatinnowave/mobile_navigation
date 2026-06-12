from dataclasses import dataclass, field
from typing import Optional

@dataclass
class SemanticNode:
    node_type: str

    metadata: dict = field(
        default_factory=dict
    )

    children: list["SemanticNode"] = field(
        default_factory=list
    )