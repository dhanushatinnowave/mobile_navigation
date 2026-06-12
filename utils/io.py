"""IO utility module for reading and writing XML and navigation data."""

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

def save_xml_to_file(xml_content: str, file_path: str) -> None:
    """Save XML content to file.

    Args:
        xml_content: XML string to save
        file_path: Path where XML file will be saved
    """
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(xml_content)
    print(f"XML saved to {file_path}")


def save_json_formatted(data: dict, file_path: str, indent: int = 2) -> None:
    """Save data to JSON file with proper formatting.

    Args:
        data: Dictionary to serialize
        file_path: Path where JSON file will be saved
        indent: Number of spaces for indentation
    """
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=indent, ensure_ascii=False)
    print(f"JSON saved to {file_path}")
