"""
Name: ordered_explorer.py
Description: Logic for systematic exploration of UI elements based on semantic tree order, including scrolling and sub-screen handling.
            Uses TreeWalker for consistent tree traversal.
            Uses TreeSerializer for clean JSON persistence.
Used by: main.py
"""

from time import sleep
from typing import List, Optional
from pathlib import Path
from appium.webdriver.common.appiumby import AppiumBy

from core.hierarchy.parser import XMLParser
from core.hierarchy.builder import HierarchyBuilder
from core.hierarchy.models import SemanticNode
from core.traversal.tree_walker import TreeWalker
from core.serialization.tree_serializer import TreeSerializer
from utils.io import save_tree_to_file
from utils.scroll import swipe_up, swipe_down, swipe_to_top
from _types.types import Driver, Element

class OrderedExplorer:
    """
    Explores settings in the exact order they appear in the semantic tree.
    Uses real-time DOM analysis to decide when to scroll.
    
    Uses:
    - TreeWalker for finding setting items
    - TreeSerializer for clean JSON persistence
    """

    def __init__(self, driver: Driver):
        self.driver: Driver = driver

    def explore_all(self, root_tree: SemanticNode) -> None:
        """
        Main entry point to explore all setting_items in the provided tree.
        
        Uses TreeWalker to find items instead of custom recursive functions.
        """
        # Use TreeWalker instead of custom _get_ordered_items
        target_items = TreeWalker.find_nodes(
            root=root_tree,
            predicate=lambda n: n.node_type == "setting_item"
        )
        print(f"\n[OrderedExplorer] Indexed {len(target_items)} items for exploration.")

        for index, target_node in enumerate(target_items):
            title = target_node.title or "Unknown"
            print(f"\n--- [{index + 1}/{len(target_items)}] Target: {title} ---")

            if self._locate_and_click(target_node):
                self._capture_and_save_screen(title)
                print(f"--- Completed: {title} ---")
            else:
                print(f"!!! Error: Could not find or reach {title}")

    def _locate_and_click(self, target_node: SemanticNode) -> bool:
        """
        Scrolls until the element is found and clicked.
        """
        title = target_node.title
        res_id = target_node.resource_id
        
        for attempt in range(3):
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
        """
        Captures the current viewport and saves it as a semantic tree.
        Uses TreeSerializer for clean JSON persistence.
        """
        sleep(2)
        print(f"--- [Sub-Screen] Saving viewport for: {title} ---")
        
        xml = self.driver.page_source
        parser = XMLParser.from_xml_string(xml)
        semantic_tree = HierarchyBuilder().build(parser.xml_to_raw_tree())
        
        # Convert to persisted format (clean JSON)
        persisted_tree = TreeSerializer.to_persisted(semantic_tree)
        json_str = TreeSerializer.to_json(persisted_tree)
        
        safe_name = title.lower().replace(" ", "_").replace("/", "_")
        output_path = Path("storage/screens/trees") / f"{safe_name}.json"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(json_str)
        
        print(f"Saved to {output_path}")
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

