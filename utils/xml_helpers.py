from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import xml.etree.ElementTree as ET
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver
    from selenium.webdriver.remote.webelement import WebElement

    Element = ET.Element


def parse_bounds(bounds_text: str) -> tuple[int, int, int, int]:
    parts = bounds_text.replace("[", "").replace("]", "").split()
    left, right = parts[0], parts[1]
    x1, y1 = map(int, left.split(","))
    x2, y2 = map(int, right.split(","))
    return x1, y1, x2, y2


def find_scrollable_container(
    root: Element,
    resource_id: str | None = None,
    scrollable: bool = True,
) -> Element | None:
    """Find scrollable container by resource_id or scrollable attribute.
    
    Args:
        root: XML root element
        resource_id: Optional specific resource-id to match
        scrollable: Whether to match scrollable="true" attribute as fallback
    
    Returns:
        Matching element or None
    """
    for node in root.iter():
        if resource_id and node.attrib.get("resource-id") == resource_id:
            return node
        if scrollable and node.attrib.get("scrollable") == "true":
            return node
    return None


def find_last_list_item_text(
    root: Element,
    container_resource_id: str | None = None,
    list_item_tag: str = "LinearLayout",
    text_tag: str = "TextView",
) -> str:
    """Find text of last clickable list item in scrollable container.
    
    Args:
        root: XML root element
        container_resource_id: Optional resource-id of scrollable container
        list_item_tag: Tag name pattern for list items (default: LinearLayout)
        text_tag: Tag name pattern for text elements (default: TextView)
    
    Returns:
        Text content of last list item
    
    Raises:
        ValueError: If container or list items not found
    """
    container = find_scrollable_container(root, resource_id=container_resource_id)
    if container is None:
        raise ValueError("Scrollable container not found in XML")

    list_items = [
        node for node in container.iter()
        if node.tag.endswith(list_item_tag) and node.attrib.get("clickable") == "true"
    ]
    if not list_items:
        raise ValueError("No clickable list items found inside scrollable container")

    last_item = list_items[-1]
    for node in last_item.iter():
        if node.tag.endswith(text_tag) and node.attrib.get("text", "").strip():
            return node.attrib["text"]

    raise ValueError("No text label found for last list item")


def xpath_text_literal(text: str) -> str:
    if "'" not in text:
        return f"'{text}'"
    if '"' not in text:
        return f'"{text}"'

    parts = text.split("'")
    quoted = []
    for i, part in enumerate(parts):
        if part:
            quoted.append(f"'{part}'")
        if i != len(parts) - 1:
            quoted.append('"' + "'" + '"')
    return "concat(" + ", ".join(quoted) + ")"
