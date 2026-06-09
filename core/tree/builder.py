from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING, Optional

from _types.types import TextSummary
from core.tree.node import NavigationNode
from config.locators import SCROLLABLE_VIEW, LIST_ITEMS_TITLE, LIST_ITEMS_SUMMARY

if TYPE_CHECKING:
    import xml.etree.ElementTree as _ET

    Element = _ET.Element


def _clean_tag(tag: str) -> str:
    """Remove XML namespace from tag name.
    
    Args:
        tag: Full tag with potential namespace
    
    Returns:
        Clean tag name without namespace
    """
    return tag.split("}")[-1]


def load_xml(xml_path: str) -> Element:
    """Load XML file and return root element.
    
    Args:
        xml_path: Path to XML file
    
    Returns:
        Root Element from parsed XML
    """
    tree: ET.ElementTree = ET.parse(xml_path)
    return tree.getroot()


def _extract_node_text(node: Element) -> TextSummary:
    """Extract text and summary from XML node.
    
    Args:
        node: XML Element to extract from
    
    Returns:
        Tuple of (text, summary)
    """
    text = node.attrib.get("text")
    summary = node.attrib.get("content-desc") or node.attrib.get("summary")

    if not text or not text.strip():
        title_node = node.find(f".//*[@resource-id='{LIST_ITEMS_TITLE}']")
        if title_node is not None:
            text = title_node.attrib.get("text", text)

    if not summary or not summary.strip():
        summary_node = node.find(f".//*[@resource-id='{LIST_ITEMS_SUMMARY}']")
        if summary_node is not None:
            summary = summary_node.attrib.get("text", summary)

    return (text.strip() if isinstance(text, str) and text.strip() else None,
            summary.strip() if isinstance(summary, str) and summary.strip() else None)


def _build_node(element: Element, depth: int = 0) -> NavigationNode:
    """Build NavigationNode from XML element recursively.
    
    Args:
        element: XML Element to build from
        depth: Current depth in tree
    
    Returns:
        NavigationNode with children
    """
    from _types.types import Bounds
    
    def _parse_bounds(bounds_text: str) -> Optional[Bounds]:
        try:
            from utils.xml import parse_bounds
            return parse_bounds(bounds_text)
        except Exception:
            return None
    
    resource_id = element.attrib.get("resource-id")
    text, summary = _extract_node_text(element)
    clickable = element.attrib.get("clickable") == "true"
    bounds = None
    if (raw_bounds := element.attrib.get("bounds")):
        bounds = _parse_bounds(raw_bounds)

    node = NavigationNode(
        tag=_clean_tag(element.tag),
        resource_id=resource_id,
        text=text,
        summary=summary,
        clickable=clickable,
        bounds=bounds,
        depth=depth,
    )

    for child in element:
        child_node = _build_node(child, depth=depth + 1)
        node.add_child(child_node)

    return node


def find_scrollable_container(
    root: Element,
    resource_id: Optional[str] = SCROLLABLE_VIEW,
    scrollable: bool = True,
) -> Optional[Element]:
    """Find scrollable container in XML tree.
    
    Args:
        root: Root XML Element
        resource_id: Specific resource-id to match
        scrollable: Whether to check scrollable attribute
    
    Returns:
        Scrollable Element or None
    """
    for node in root.iter():
        if resource_id and node.attrib.get("resource-id") == resource_id:
            return node
        if scrollable and node.attrib.get("scrollable") == "true":
            return node
    return None


def build_navigation_tree(
    xml_source: Optional[str] = None,
    xml_root: Optional[Element] = None,
    scrollable_resource_id: Optional[str] = SCROLLABLE_VIEW,
) -> NavigationNode:
    """Build navigation tree from XML source or root element.
    
    Args:
        xml_source: Path to XML file (used if xml_root is None)
        xml_root: Pre-parsed XML root Element
        scrollable_resource_id: Resource ID to find scrollable container
    
    Returns:
        Root NavigationNode tree
    
    Raises:
        ValueError: If required XML or container not found
    """
    if xml_root is None:
        if xml_source is None:
            raise ValueError("Either xml_source or xml_root must be provided")
        xml_root = load_xml(xml_source)

    container = find_scrollable_container(xml_root, resource_id=scrollable_resource_id)
    if container is None:
        raise ValueError("Scrollable navigation container not found")

    return _build_node(container, depth=0)
