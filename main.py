"""
Name: main.py
Description: Entry point for the mobile navigation app. Orchestrates driver setup, initial screen capture, and systematic exploration of settings.
Used by: External execution (EntryPoint)
"""

import time
from pathlib import Path
from typing import List
from core.driver.appium_manager import AppiumManager
from core.hierarchy.builder import HierarchyBuilder
from core.hierarchy.parser import XMLParser
from core.hierarchy.models import SemanticNode
from core.navigation.ordered_explorer import OrderedExplorer
from utils.io import save_tree_to_file
from utils.scroll import swipe_to_top, swipe_up

def main() -> None:
    """
    Main entry point for the mobile navigation application.
    Orchestrates driver setup, performs a full crawl of the home page,
    and then systematic exploration of all discovered items.
    """
    manager = AppiumManager()
    driver = None

    try:
        driver = manager.create_driver()
        print("\nWaiting for app to load...")
        time.sleep(3)

        # 1. Reset to top
        print("\nSwiping to top...")
        swipe_to_top(driver)

        # 2. Perform Full Crawl to build Master Tree
        print("\nStarting full crawl of Settings home...")
        master_items: List[SemanticNode] = []
        seen_keys: set = set()
        last_xml = ""
        
        builder = HierarchyBuilder()
        
        while True:
            current_xml = driver.page_source
            if current_xml == last_xml:
                print("Reached bottom of screen.")
                break
            last_xml = current_xml

            # Parse current viewport
            parser = XMLParser.from_xml_string(current_xml)
            viewport_tree = builder.build(parser.xml_to_raw_tree())
            
            # Extract items from this viewport that we haven't seen
            new_items_found = 0
            for item in _get_all_setting_items(viewport_tree):
                title = item.metadata.get("title")
                res_id = item.metadata.get("resource_id")
                key = f"{title}_{res_id}"
                
                if key not in seen_keys:
                    seen_keys.add(key)
                    master_items.append(item)
                    new_items_found += 1
            
            print(f"Viewport analyzed. Found {new_items_found} new items. Total: {len(master_items)}")
            
            # Scroll down
            swipe_up(driver)
            time.sleep(1.5)

        # 3. Assemble and Save Master Tree
        semantic_tree = SemanticNode(
            node_type="screen",
            metadata={"title": "Settings Home (Full)"},
            children=master_items
        )

        tree_dir = Path("storage/screens/trees")
        tree_dir.mkdir(parents=True, exist_ok=True)
        save_tree_to_file(semantic_tree, str(tree_dir / "settings_home.json"))
        print(f"\nFull Home Tree saved with {len(master_items)} unique items.")

        # 4. Reset to top before starting individual exploration
        print("\nResetting to top for exploration...")
        swipe_to_top(driver)

        # 5. Start systematic exploration
        print("\nStarting systematic exploration...")
        explorer = OrderedExplorer(driver)
        explorer.explore_all(semantic_tree)

    except Exception as e:
        print(f"\nAn error occurred during execution: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver:
            manager.stop_driver(driver)
            print("\nDriver session closed.")

def _get_all_setting_items(node: SemanticNode) -> List[SemanticNode]:
    """Helper to flat-extract all setting_item nodes from a tree."""
    items = []
    if node.node_type == "setting_item":
        items.append(node)
    for child in node.children:
        items.extend(_get_all_setting_items(child))
    return items

if __name__ == "__main__":
    main()
