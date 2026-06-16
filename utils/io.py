"""
Name: io.py
Description: IO utility module for reading and writing XML and JSON navigation data.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from __future__ import annotations

import json
from pathlib import Path

from dataclasses import asdict, is_dataclass

def save_tree_to_file(tree, file_path: str) -> None:
    """
    Save a SemanticNode tree to JSON.
    """

    Path(file_path).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    data = asdict(tree) if is_dataclass(tree) else tree

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(
            data,
            f,
            indent=2,
            ensure_ascii=False
        )

    print(f"Tree saved to {file_path}")
