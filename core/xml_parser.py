from __future__ import annotations

from dataclasses import dataclass, field
import xml.etree.ElementTree as ET
from typing import TYPE_CHECKING, Optional, List, Tuple

from _types.types import Bounds, TextSummary

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
    from selenium.webdriver.remote.webelement import WebElement
    import xml.etree.ElementTree as _ET

    Element = _ET.Element
    ElementTree = _ET.ElementTree

from config.locators import (
    SCROLLABLE_VIEW,
    HOME_LIST_ITEMS,
    ICON_FRAME,
    TEXT_FRAME,
    LIST_ITEMS_TITLE,
    LIST_ITEMS_SUMMARY,
)


@dataclass
class NavigationNode:
    tag: str
    resource_id: Optional[str] = None
    text: Optional[str] = None
    summary: Optional[str] = None
    clickable: bool = False
    bounds: Optional[Tuple[int, int, int, int]] = None
    depth: int = 0
    children: List["NavigationNode"] = field(default_factory=list)

    def add_child(self, child: "NavigationNode") -> None:
        self.children.append(child)


def _clean_tag(tag: str) -> str:
    return tag.split("}")[-1]


def parse_bounds(bounds_text: str) -> Bounds:
    cleaned = bounds_text.replace("[", "").replace("]", "")
    left, right = cleaned.split()
    x1, y1 = map(int, left.split(","))
    x2, y2 = map(int, right.split(","))
    return x1, y1, x2, y2


def load_xml(xml_path: str) -> Element:
    tree: ElementTree = ET.parse(xml_path)
    return tree.getroot()


def find_scrollable_container(
    root: Element,
    resource_id: Optional[str] = SCROLLABLE_VIEW,
    scrollable: bool = True,
) -> Optional[Element]:
    for node in root.iter():
        if resource_id and node.attrib.get("resource-id") == resource_id:
            return node
        if scrollable and node.attrib.get("scrollable") == "true":
            return node
    return None


def _extract_node_text(node: Element) -> TextSummary:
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
    resource_id = element.attrib.get("resource-id")
    text, summary = _extract_node_text(element)
    clickable = element.attrib.get("clickable") == "true"
    bounds = None
    if (raw_bounds := element.attrib.get("bounds")):
        try:
            bounds = parse_bounds(raw_bounds)
        except Exception:
            bounds = None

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


def build_navigation_tree(
    xml_source: Optional[str] = None,
    xml_root: Optional[Element] = None,
    scrollable_resource_id: Optional[str] = SCROLLABLE_VIEW,
) -> NavigationNode:
    if xml_root is None:
        if xml_source is None:
            raise ValueError("Either xml_source or xml_root must be provided")
        xml_root = load_xml(xml_source)

    container = find_scrollable_container(xml_root, resource_id=scrollable_resource_id)
    if container is None:
        raise ValueError("Scrollable navigation container not found")

    return _build_node(container, depth=0)


def flatten_navigation_nodes(node: NavigationNode) -> List[NavigationNode]:
    flat = [node]
    for child in node.children:
        flat.extend(flatten_navigation_nodes(child))
    return flat


def print_navigation_tree(node: NavigationNode, indent: int = 0) -> None:
    prefix = "  " * indent
    node_id = f" [{node.resource_id}]" if node.resource_id else ""
    node_text = f" text='{node.text}'" if node.text else ""
    node_summary = f" summary='{node.summary}'" if node.summary else ""
    node_click = " clickable" if node.clickable else ""
    node_bounds = f" bounds={node.bounds}" if node.bounds else ""
    print(f"{prefix}- {node.tag}{node_id}{node_text}{node_summary}{node_click}{node_bounds}")
    for child in node.children:
        print_navigation_tree(child, indent + 1)
