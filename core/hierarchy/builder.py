from core.hierarchy.parser import RawNode
from core.hierarchy.models import SemanticNode


class HierarchyBuilder:

    IMPORTANT_ATTRIBUTES = {
        "class",
        "resource-id",
        "text",
        "content-desc",

        "clickable",
        "scrollable",
        "checkable",
        "checked",

        "enabled",
        "selected",

        "bounds"
    }

    def build(
        self,
        root: RawNode
    ) -> SemanticNode:

        screen = SemanticNode(
            node_type="screen"
        )

        self._walk(
            raw=root,
            parent=screen
        )

        return screen
    
    def _is_scroll_container(
        self,
        node: RawNode
    ) -> bool:

        if node.attributes.get("scrollable") == "true":
            return True

        tag = node.tag.lower()

        scroll_tags = [
            "scrollview",
            "nestedscrollview",
            "recyclerview",
            "listview"
        ]

        return any(x in tag for x in scroll_tags)
    
    def _is_clickable(
        self,
        node: RawNode
    ) -> bool:

        return node.attributes.get(
            "clickable"
        ) == "true"
    
    def _extract_texts(
        self,
        node: RawNode
    ) -> list[str]:

        texts = []

        text = node.attributes.get("text")

        if text:
            texts.append(text)

        for child in node.children:
            texts.extend(
                self._extract_texts(child)
            )

        return texts
    
    def _build_setting_item(
        self,
        node: RawNode
    ) -> SemanticNode:

        texts = self._extract_texts(node)

        title = texts[0] if texts else None

        summary = None

        if len(texts) > 1:
            summary = texts[1]

        resource_id = node.attributes.get(
            "resource-id"
        )

        return SemanticNode(
            node_type="setting_item",
            metadata={
                "title": title,
                "summary": summary,
                "resource_id": resource_id,
                "clickable": True,
                "bounds": node.attributes.get("bounds"),
                "class": node.attributes.get("class"),
                "enabled": node.attributes.get("enabled")
            }
        )
    
    def _walk(
        self,
        raw: RawNode,
        parent: SemanticNode
    ):

        if self._is_scroll_container(raw):

            scroll_node = SemanticNode(
                node_type="scroll_container",
                metadata={
                    "scrollable": True,
                    "resource_id": raw.attributes.get(
                        "resource-id"
                    )
                }
            )

            parent.children.append(
                scroll_node
            )

            parent = scroll_node

        elif self._is_clickable(raw):

            item = self._build_setting_item(
                raw
            )

            parent.children.append(item)

            return

        for child in raw.children:

            self._walk(
                child,
                parent
            )