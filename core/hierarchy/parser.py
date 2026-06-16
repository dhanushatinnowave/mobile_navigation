"""
Name: parser.py
Description: Converts raw Android UI XML strings or files into a structured RawNode tree for analysis.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from __future__ import annotations
from pathlib import Path
from typing import Optional
from xml.etree import ElementTree as ET
from core.hierarchy._types import RawNode
from _types.types import XMLString

class XMLParser:
    """Parses Android UI XML into a RawNode tree structure."""

    def __init__(self, xml_path: Optional[str | Path] = None, xml_content: Optional[XMLString] = None):
        """
        Initializes the parser with either a file path or direct XML content string.
        """
        self.xml_path = Path(xml_path) if xml_path else None
        self._xml_content = xml_content
        self._node_counter = 0

        if self.xml_path and not self.xml_path.exists():
            raise FileNotFoundError(f"XML file not found: {self.xml_path}")

    def xml_to_raw_tree(self) -> RawNode:
        """
        Main entry point to convert XML (from file or string) into a RawNode tree.
        """
        if self._xml_content:
            root_element = ET.fromstring(self._xml_content)
        elif self.xml_path:
            tree = ET.parse(self.xml_path)
            root_element = tree.getroot()
        else:
            raise ValueError("No XML source provided (path or content).")

        return self._build_node(
            element=root_element,
            parent_id=None
        )
    
    def _generate_node_id(self) -> str:
        """Generates a unique sequential ID for each node."""
        node_id = f"node_{self._node_counter}"
        self._node_counter += 1
        return node_id

    def _build_node(self, element: ET.Element, parent_id: Optional[str]) -> RawNode:
        """Recursively builds the RawNode tree from XML elements."""
        node_id = self._generate_node_id()

        node = RawNode(
            node_id=node_id,
            tag=element.tag,
            attributes=dict(element.attrib),
            parent_id=parent_id,
            children=[]
        )

        for child in element:
            child_node = self._build_node(
                element=child,
                parent_id=node_id
            )
            node.children.append(child_node)

        return node
    
    @classmethod
    def from_xml_string(cls, xml_content: XMLString) -> XMLParser:
        """Factory method to create a parser from a raw XML string."""
        return cls(xml_content=xml_content)
