from time import sleep
from pathlib import Path
from core.hierarchy.parser import XMLParser
from core.hierarchy.builder import HierarchyBuilder
from utils.io import save_tree_to_file
from utils.scroll import swipe_up, swipe_to_top

class OrderedExplorer:
    """
    Explores settings in the exact order they appear in the semantic tree.
    Uses real-time DOM analysis to decide when to scroll.
    """

    def __init__(self, driver):
        self.driver = driver

    def explore_all(self, root_tree):
        """
        Main entry point to explore all setting_items in the provided tree.
        """
        # 1. Extract all setting items in document order (indexing)
        target_items = self._get_ordered_items(root_tree)
        print(f"\n[OrderedExplorer] Indexed {len(target_items)} items for exploration.")

        # 2. Iterate through the indexed list
        for index, target_node in enumerate(target_items):
            title = target_node.metadata.get("title") or "Unknown"
            print(f"\n--- [{index + 1}/{len(target_items)}] Target: {title} ---")

            # 3. Handle visibility and navigation
            success = self._locate_and_click(target_node)
            
            if success:
                # 4. Perform the "Sub-screen" logic: Crawl -> Reset -> Back
                self._handle_sub_screen(title)
                print(f"--- Completed: {title} ---")
            else:
                print(f"!!! Error: Could not find or reach {title} after multiple attempts.")

    def _get_ordered_items(self, node):
        """Index all setting_item nodes in the tree using DFS (document order)."""
        items = []
        if node.node_type == "setting_item":
            items.append(node)
        for child in node.children:
            items.extend(self._get_ordered_items(child))
        return items

    def _locate_and_click(self, target_node):
        """
        Ensures the element is in the current XML. 
        If not, it scrolls down (swipe up) one viewport at a time.
        """
        title = target_node.metadata.get("title")
        res_id = target_node.metadata.get("resource_id")
        
        max_scroll_attempts = 15
        for attempt in range(max_scroll_attempts):
            element = self._find_element_in_current_dom(title, res_id)
            
            if element:
                if element.is_displayed():
                    # Move slightly down if it's too close to the top/bottom edges
                    self._ensure_comfortable_visibility(element)
                    element.click()
                    return True

            print(f"Item '{title}' not visible. Scrolling down (Attempt {attempt + 1})...")
            swipe_up(self.driver)
            sleep(1.5)

        return False

    def _ensure_comfortable_visibility(self, element):
        """Simple check to make sure the element isn't partially obscured."""
        loc = element.location
        size = self.driver.get_window_size()
        height = size['height']
        
        if loc['y'] < 200:
            swipe_down(self.driver)
            sleep(1)
        elif loc['y'] > height - 300:
            swipe_up(self.driver)
            sleep(1)

    def _find_element_in_current_dom(self, title, res_id):
        """Attempts to find the element in the live DOM."""
        from appium.webdriver.common.appiumby import AppiumBy
        
        # Try by Title
        if title:
            try:
                selector = f'new UiSelector().text("{title}")'
                return self.driver.find_element(AppiumBy.ANDROID_UIAUTOMATOR, selector)
            except:
                pass
        
        # Try by Resource ID
        if res_id:
            try:
                return self.driver.find_element(AppiumBy.ID, res_id)
            except:
                pass
        
        return None

    def _handle_sub_screen(self, parent_title):
        """
        Logic for the sub-page: 
        1. Wait for load.
        2. Capture ONLY the current single viewport.
        3. Use a robust go_back method to return to Home.
        """
        sleep(2)
        print(f"--- [Sub-Screen] Capturing Viewport for: {parent_title} ---")
        
        # Capture current viewport logic
        xml = self.driver.page_source
        parser = XMLParser.from_xml_string(xml)
        raw_tree = parser.xml_to_raw_tree()
        semantic_tree = HierarchyBuilder().build(raw_tree)
        
        safe_name = parent_title.lower().replace(" ", "_").replace("/", "_")
        output_path = Path("storage/screens/trees") / f"{safe_name}.json"
        save_tree_to_file(semantic_tree, str(output_path))
        
        # Go back immediately after viewport capture
        print("Returning to Home...")
        self._go_back()
        sleep(2) # Wait for Home to stabilize

    def _go_back(self):
        """Robust back button handler that checks for common navigation buttons."""
        from appium.webdriver.common.appiumby import AppiumBy
        
        candidates = [
            "Navigate up",
            "Back",
        ]

        # 1. Try accessibility IDs (standard Android back buttons)
        for desc in candidates:
            try:
                button = self.driver.find_element(
                    AppiumBy.ACCESSIBILITY_ID,
                    desc,
                )
                button.click()
                return
            except:
                pass

        # 2. Try the physical/system back button if internal buttons fail
        try:
            self.driver.back()
        except Exception as e:
            print(f"Warning: System back also failed: {e}")
