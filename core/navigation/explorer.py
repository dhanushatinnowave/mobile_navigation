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

    def go_back(
        self,
    ):

        print(
            "\nReturning home..."
        )

        try:

            navigate_up = (
                self.driver.find_element(
                    AppiumBy.ACCESSIBILITY_ID,
                    "Navigate up",
                )
            )

            navigate_up.click()

        except Exception:

            print(
                "Navigate up button "
                "not found."
            )

            return

        sleep(2)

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