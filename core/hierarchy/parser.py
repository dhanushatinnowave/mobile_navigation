from __future__ import annotations

from pathlib import Path
from xml.etree import ElementTree as ET

from dataclasses import dataclass, field
from typing import Optional, Dict


@dataclass
class RawNode:
    node_id: str
    tag: str

    attributes: Dict[str, str]

    parent_id: Optional[str] = None

    children: list["RawNode"] = field(default_factory=list)


class XMLParser:

    def __init__(self, xml_path: str):

        self.xml_path = Path(xml_path)

        if not self.xml_path.exists():
            raise FileNotFoundError(
                f"XML file not found: {self.xml_path}"
            )

        self._node_counter = 0

    def xml_to_raw_tree(self) -> RawNode:
        if hasattr(
            self,
            "_xml_content"
        ):

            root_element = ET.fromstring(
                self._xml_content
            )

        else:

            tree = ET.parse(
                self.xml_path
            )

            root_element = tree.getroot()

        return self._build_node(
            element=root_element,
            parent_id=None
        )
    
    def _generate_node_id(self) -> str:

        node_id = f"node_{self._node_counter}"

        self._node_counter += 1

        return node_id

    def _build_node(
        self,
        element: ET.Element,
        parent_id: Optional[str]
    ) -> RawNode:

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
    def from_xml_string(
        cls,
        xml_content: str
    ) -> "XMLParser":

        parser = cls.__new__(cls)

        parser.xml_path = None

        parser._node_counter = 0

        parser._xml_content = xml_content

        return parser