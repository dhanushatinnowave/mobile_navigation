from __future__ import annotations
from time import sleep

from appium.webdriver.common.appiumby import AppiumBy

from core.hierarchy.models import (
    SemanticNode,
)

from utils.scroll import (
    swipe_up,
    swipe_down,
    _parse_bounds,
)


class Explorer:

    def __init__(
        self,
        driver,
    ):
        self.driver = driver

    def explore(
        self,
        root,
    ):

        setting_items = (
            self.find_setting_items(
                root
            )
        )

        print(
            f"\nFound "
            f"{len(setting_items)} "
            f"setting items"
        )

        if not setting_items:
            return

        for item in setting_items:

            title = (
                item.metadata.get(
                    "title"
                )
                or "unknown"
            )

            print(
                f"\nClicking:"
                f" {title}"
            )

            success = (
                self.click_setting_item(
                    item
                )
            )

            if not success:

                print(
                    f"Failed to locate: "
                    f"{title}"
                )

                continue

            sleep(2)

            self.capture_child_screen(
                item
            )

            self.go_back()

            sleep(2)

    def find_setting_items(
        self,
        root,
    ):

        results = []

        def walk(
            node,
        ):

            if (
                node.node_type
                == "setting_item"
            ):
                results.append(
                    node
                )

            for child in node.children:

                walk(child)

        walk(root)

        return results

    def click_setting_item(
        self,
        node,
    ):

        element = (
            self.smart_locate_node(
                node
            )
        )

        if element is None:
            return False

        element.click()

        return True

    def smart_locate_node(self, node, max_swipes=15):
        """Locate a node by swiping up or down based on its metadata bounds."""
        metadata = node.metadata
        bounds_str = metadata.get("bounds")
        
        if not bounds_str:
            return self.locate_node(node)

        _, target_top, _, target_bottom = _parse_bounds(bounds_str)
        target_center_y = (target_top + target_bottom) // 2

        window_size = self.driver.get_window_size()
        screen_height = window_size['height']

        for _ in range(max_swipes):
            element = self.locate_node(node)
            if element:
                loc = element.location
                # If element is visible on screen, return it
                if 0 <= loc['y'] <= screen_height:
                    return element
            
            # If not found or not visible, determine direction based on bounds
            # If target_center_y is greater than screen_height, it's likely below
            if target_center_y > screen_height:
                swipe_up(self.driver) # Swipe up to move content up (scroll down)
            else:
                swipe_down(self.driver) # Swipe down to move content down (scroll up)
            
            sleep(0.5)

        return None

    def capture_child_screen(
        self,
        node,
    ):

        from pathlib import Path

        from core.hierarchy.parser import (
            XMLParser,
        )

        from core.hierarchy.builder import (
            HierarchyBuilder,
        )

        from utils.io import (
            save_tree_to_file,
        )

        title = (
            node.metadata.get(
                "title"
            )
            or "unknown"
        )

        print(
            f"\nCapturing:"
            f" {title}"
        )

        xml = (
            self.driver.page_source
        )

        parser = (
            XMLParser.from_xml_string(
                xml
            )
        )

        raw_tree = (
            parser.xml_to_raw_tree()
        )

        semantic_tree = (
            HierarchyBuilder().build(
                raw_tree
            )
        )

        safe_name = (
            title.lower()
            .replace(" ", "_")
            .replace("/", "_")
        )

        output_path = (
            Path(
                "storage/screens/trees"
            )
            / f"{safe_name}.json"
        )

        save_tree_to_file(
            semantic_tree,
            str(output_path)
        )

        print(
            f"Saved tree:"
            f" {output_path}"
        )

    def go_back(self):
        candidates = [
            "Navigate up",
            "Back",
        ]

        for desc in candidates:
            try:
                button = self.driver.find_element(
                    AppiumBy.ACCESSIBILITY_ID,
                    desc,
                )

                button.click()
                return

            except Exception:
                pass

        raise Exception(
            "Back button not found"
        )

    def locate_node(
        self,
        node: SemanticNode,
    ):

        metadata = (
            node.metadata
        )

        resource_id = (
            metadata.get(
                "resource_id"
            )
        )

        title = (
            metadata.get(
                "title"
            )
        )

        if resource_id:

            try:

                return (
                    self.driver.find_element(
                        AppiumBy.ID,
                        resource_id,
                    )
                )

            except Exception:
                pass

        if title:

            try:

                return (
                    self.driver.find_element(
                        AppiumBy.ANDROID_UIAUTOMATOR,
                        (
                            'new UiSelector()'
                            f'.text("{title}")'
                        ),
                    )
                )

            except Exception:
                pass

        return None