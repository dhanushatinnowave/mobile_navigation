"""
Name: io.py
Description: IO utility module for reading and writing XML and JSON navigation data.
            Now uses TreeSerializer for clean JSON persistence.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Union
from core.models.semantic_node import SemanticNode
from core.models.persisted_node import PersistedNode
from core.serialization.tree_serializer import TreeSerializer


def save_tree_to_file(
    tree: Union[SemanticNode, PersistedNode],
    file_path: str
) -> None:
    """
    Save a SemanticNode or PersistedNode tree to JSON.
    
    If given a SemanticNode (runtime), automatically converts to PersistedNode
    before serialization to ensure clean JSON without runtime metadata.
    
    Args:
        tree: SemanticNode (runtime) or PersistedNode (clean)
        file_path: Path where to save the JSON file
    
    Example:
        # Save runtime node (will be cleaned automatically)
        save_tree_to_file(semantic_tree, "output.json")
        
        # Save persisted node directly
        persisted = TreeSerializer.to_persisted(semantic_tree)
        save_tree_to_file(persisted, "output.json")
    """
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    
    # If given a SemanticNode, convert to PersistedNode first
    if isinstance(tree, SemanticNode):
        persisted_tree = TreeSerializer.to_persisted(tree)
        json_str = TreeSerializer.to_json(persisted_tree)
    elif isinstance(tree, PersistedNode):
        json_str = TreeSerializer.to_json(tree)
    else:
        raise TypeError(f"Expected SemanticNode or PersistedNode, got {type(tree)}")
    
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(json_str)
    
    print(f"Tree saved to {file_path}")


def load_tree_from_file(file_path: str) -> PersistedNode:
    """
    Load a PersistedNode tree from JSON file.
    
    Args:
        file_path: Path to the JSON file
    
    Returns:
        PersistedNode parsed from JSON
    
    Raises:
        FileNotFoundError: If file doesn't exist
        json.JSONDecodeError: If JSON is invalid
    
    Example:
        tree = load_tree_from_file("output.json")
    """
    if not Path(file_path).exists():
        raise FileNotFoundError(f"File not found: {file_path}")
    
    with open(file_path, "r", encoding="utf-8") as f:
        json_str = f.read()
    
    return TreeSerializer.from_json(json_str)
