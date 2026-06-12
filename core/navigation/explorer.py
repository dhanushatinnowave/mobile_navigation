from time import sleep

from appium.webdriver.common.appiumby import AppiumBy

from core.hierarchy.models import (
    SemanticNode,
)


class Explorer:

    def __init__(
        self,
        driver,
    ):
        self.driver = driver

    def explore(
        self,
        root: SemanticNode,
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

        first_item = (
            setting_items[0]
        )

        title = (
            first_item.metadata.get(
                "title"
            )
        )

        print(
            f"\nClicking:"
            f" {title}"
        )

        success = (
            self.click_setting_item(
                first_item
            )
        )

        if not success:

            print(
                "\nFailed to locate item."
            )

            return

        sleep(2)

        self.capture_child_screen(
            first_item
        )

        self.go_back()

    def find_setting_items(
        self,
        root: SemanticNode,
    ):

        results = []

        def walk(
            node: SemanticNode,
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
        node: SemanticNode,
    ) -> bool:

        element = (
            self.locate_node(
                node
            )
        )

        if element is None:
            return False

        element.click()

        return True

    def capture_child_screen(
            self,
            node: SemanticNode,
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
        print("\nReturning home...")

        self.driver.back()

        sleep(3)

        current_xml = self.driver.page_source

        if "Network & internet" in current_xml:
            print("Still on child screen.")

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