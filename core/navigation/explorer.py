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
                f"\n--- Checking: {title} ---"
            )

            # Bring it to the viewport before clicking
            element = self.smart_locate_node(item)

            if element is None:
                print(f"Skipping {title}: Could not scroll to it")
                continue

            print(f"Clicking: {title}")
            element.click()

            sleep(3) # Wait for page load

            self.capture_child_screen(
                item
            )

            # RESET state in the child screen if needed (Future improvement)
            # swipe_to_top(self.driver) 

            self.go_back()

            sleep(3) # Wait for home screen to stabilize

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

        coords = _parse_bounds(bounds_str)
        if not coords:
            return self.locate_node(node)
            
        _, target_top, _, target_bottom = coords
        target_center_y = (target_top + target_bottom) // 2

        window_size = self.driver.get_window_size()
        screen_height = window_size['height']
        comfort_center = screen_height // 2

        print(f"Target Y: {target_center_y}, Screen Height: {screen_height}")

        for i in range(max_swipes):
            element = self.locate_node(node)
            if element:
                # Get actual element location on screen
                loc = element.location
                size = element.size
                el_top = loc['y']
                el_bottom = loc['y'] + size['height']
                
                # Check if it's reasonably visible (not hidden behind header/footer)
                if el_top >= 200 and el_bottom <= screen_height - 200:
                    print(f"Found {node.metadata.get('title')} in viewport")
                    return element
                else:
                    print(f"Found but outside comfortable viewport. Adjusting...")
            
            # Decide direction based on where the element IS relative to where we WANT it (the center)
            if target_center_y > comfort_center:
                print(f"Swiping UP (Scroll Down) towards target bottom Attempt {i+1}")
                swipe_up(self.driver) 
            else:
                print(f"Swiping DOWN (Scroll Up) towards target top Attempt {i+1}")
                swipe_down(self.driver) 
            
            sleep(1)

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