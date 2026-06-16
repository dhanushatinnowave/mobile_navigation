"""
Name: ordered_explorer.py
Description: Logic for systematic exploration of UI elements based on semantic tree order, including scrolling and sub-screen handling.
Used by: main.py
"""

from time import sleep
from typing import List, Optional
from pathlib import Path
from appium.webdriver.common.appiumby import AppiumBy

from core.hierarchy.parser import XMLParser
from core.hierarchy.builder import HierarchyBuilder
from core.hierarchy.models import SemanticNode
from utils.io import save_tree_to_file
from utils.scroll import swipe_up, swipe_down, swipe_to_top
from _types.types import Driver, Element

class OrderedExplorer:
    """
    Explores settings in the exact order they appear in the semantic tree.
    Uses real-time DOM analysis to decide when to scroll.
    """

    def __init__(self, driver: Driver):
        self.driver: Driver = driver

    def explore_all(self, root_tree: SemanticNode) -> None:
        """
        Main entry point to explore all setting_items in the provided tree.
        """
        target_items = self._get_ordered_items(root_tree)
        print(f"\n[OrderedExplorer] Indexed {len(target_items)} items for exploration.")

        for index, target_node in enumerate(target_items):
            title = target_node.metadata.get("title") or "Unknown"
            print(f"\n--- [{index + 1}/{len(target_items)}] Target: {title} ---")

            if self._locate_and_click(target_node):
                self._capture_and_save_screen(title)
                print(f"--- Completed: {title} ---")
            else:
                print(f"!!! Error: Could not find or reach {title}")

    def _get_ordered_items(self, node: SemanticNode) -> List[SemanticNode]:
        """Recursive DFS to index all setting_item nodes in document order."""
        items: List[SemanticNode] = []
        if node.node_type == "setting_item":
            items.append(node)
        for child in node.children:
            items.extend(self._get_ordered_items(child))
        return items

    def _locate_and_click(self, target_node: SemanticNode) -> bool:
        """
        Scrolls until the element is found and clicked.
        """
        title = target_node.metadata.get("title")
        res_id = target_node.metadata.get("resource_id")
        
        for attempt in range(15):
            element = self._find_element(title, res_id)
            if element and element.is_displayed():
                self._ensure_visibility(element)
                element.click()
                return True

            print(f"Item '{title}' not visible. Scrolling down (Attempt {attempt + 1})...")
            swipe_up(self.driver)
            sleep(1.5)

        return False

    def _ensure_visibility(self, element: Element) -> None:
        """Ensures the element isn't too close to the screen edges."""
        loc = element.location
        height = self.driver.get_window_size()['height']
        
        if loc['y'] < 200:
            swipe_down(self.driver)
            sleep(1)
        elif loc['y'] > height - 300:
            swipe_up(self.driver)
            sleep(1)

    def _find_element(self, title: Optional[str], res_id: Optional[str]) -> Optional[Element]:
        """Tries various selectors to find the element in the live DOM."""
        if title:
            try:
                selector = f'new UiSelector().text("{title}")'
                return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
            except:
                pass
        
        if res_id:
            try:
                return self.driver.find_element(AppiumBy.ID, res_id)
            except:
                pass
        
        return None

    def _capture_and_save_screen(self, title: str) -> None:
        """Captures the current viewport and saves it as a semantic tree."""
        sleep(2)
        print(f"--- [Sub-Screen] Saving viewport for: {title} ---")
        
        xml = self.driver.page_source
        parser = XMLParser.from_xml_string(xml)
        semantic_tree = HierarchyBuilder().build(parser.xml_to_raw_tree())
        
        safe_name = title.lower().replace(" ", "_").replace("/", "_")
        output_path = Path("storage/screens/trees") / f"{safe_name}.json"
        save_tree_to_file(semantic_tree, str(output_path))
        
        print("Returning to Home...")
        self._go_back()

    def _go_back(self) -> None:
        """Robust back navigation."""
        for desc in ["Navigate up", "Back"]:
            try:
                self.driver.find_element(AppiumBy.ACCESSIBILITY_ID, desc).click()
                sleep(2)
                return
            except:
                pass

        try:
            self.driver.back()
            sleep(2)
        except Exception as e:
            print(f"Warning: Back navigation failed: {e}")

