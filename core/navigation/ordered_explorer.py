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
        If not, it scrolls exactly like the Crawler (bringing bottom items to top).
        """
        title = target_node.metadata.get("title")
        res_id = target_node.metadata.get("resource_id")
        
        max_scroll_attempts = 10
        for attempt in range(max_scroll_attempts):
            # Check current view
            element = self._find_element_in_current_dom(title, res_id)
            
            if element:
                # Basic visibility check (Appium's is_displayed)
                if element.is_displayed():
                    element.click()
                    return True

            # If not found or not clickable, scroll down (swipe up) 
            # to bring new items into view, just like the Crawler.
            print(f"Item '{title}' not visible. Scrolling down (Attempt {attempt + 1})...")
            swipe_up(self.driver)
            sleep(2) # Wait for UI to settle

        return False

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
        2. Perform FULL crawl of the sub-page (scroll to bottom).
        3. Reset sub-page view (swipe to top).
        4. Back to return to Home.
        """
        from utils.scroll import get_last_visible_anchor, scroll_using_anchor, extract_unique_nodes

        sleep(3)
        print(f"--- [Sub-Screen] Crawling: {parent_title} ---")
        
        all_nodes = []
        last_xml = ""
        unique_keys = {"text", "resource_id", "class"}

        # Perform a full crawl of the sub-screen exactly like the main crawler
        while True:
            current_xml = self.driver.page_source
            if current_xml == last_xml:
                break
            
            last_xml = current_xml
            new_nodes = extract_unique_nodes(current_xml, unique_keys)
            all_nodes.extend(new_nodes)
            
            anchor = get_last_visible_anchor(current_xml)
            if anchor is None:
                break
                
            scroll_using_anchor(self.driver, anchor)
            sleep(1)

        print(f"Captured {len(all_nodes)} nodes from sub-screen.")

        # Save the full crawl results
        parser = XMLParser.from_xml_string(last_xml) # Use the last state or reconstruct from all_nodes
        raw_tree = parser.xml_to_raw_tree()
        semantic_tree = HierarchyBuilder().build(raw_tree)
        
        safe_name = parent_title.lower().replace(" ", "_").replace("/", "_")
        output_path = Path("storage/screens/trees") / f"{safe_name}.json"
        save_tree_to_file(semantic_tree, str(output_path))
        
        # Reset sub-page before leaving
        print("Resetting sub-screen view to top...")
        swipe_to_top(self.driver)
        sleep(1)
        
        # Go back ONLY after the full process is done
        print("Returning to Home...")
        self.driver.back()
        sleep(3) # Wait for Home to stabilize

    def _go_back(self):
        """Generic back button handler."""
        self.driver.back()
