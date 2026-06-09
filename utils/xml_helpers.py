import xml.etree.ElementTree as ET


def parse_bounds(bounds_text: str) -> tuple[int, int, int, int]:
    parts = bounds_text.replace("[", "").replace("]", "").split()
    left, right = parts[0], parts[1]
    x1, y1 = map(int, left.split(","))
    x2, y2 = map(int, right.split(","))
    return x1, y1, x2, y2


def find_scrollable_container(root: ET.Element) -> ET.Element | None:
    for node in root.iter():
        if node.attrib.get("resource-id") == "com.android.settings:id/main_content_scrollable_container":
            return node
        if node.attrib.get("scrollable") == "true":
            return node
    return None


def find_last_list_item_text(root: ET.Element) -> str:
    container = find_scrollable_container(root)
    if container is None:
        raise ValueError("Scrollable container not found in XML")

    list_items = [
        node for node in container.iter()
        if node.tag.endswith("LinearLayout") and node.attrib.get("clickable") == "true"
    ]
    if not list_items:
        raise ValueError("No clickable list items found inside scrollable container")

    last_item = list_items[-1]
    for node in last_item.iter():
        if node.tag.endswith("TextView") and node.attrib.get("text", "").strip():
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
