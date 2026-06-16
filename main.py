"""
Name: main.py
Description: Entry point for the mobile navigation app. Orchestrates driver setup, initial screen capture, and systematic exploration of settings.
Used by: External execution (EntryPoint)
"""

import time
from pathlib import Path
from core.driver.appium_manager import AppiumManager
from core.hierarchy.builder import HierarchyBuilder
from core.hierarchy.parser import XMLParser
from core.navigation.ordered_explorer import OrderedExplorer
from utils.io import save_tree_to_file
from utils.scroll import swipe_to_top

def main() -> None:
    """
    Main entry point for the mobile navigation application.
    Orchestrates driver setup, initial screen capture, and systematic exploration.
    """
    manager = AppiumManager()
    driver = None

    try:
        driver = manager.create_driver()
        print("\nWaiting for app to load...")
        time.sleep(3)

        # 1. Reset to top to ensure we start from a known state
        print("\nSwiping to top...")
        swipe_to_top(driver)

        # 2. Capture and parse the Settings home page
        print("\nCapturing Settings home page...")
        home_xml = driver.page_source
        parser = XMLParser.from_xml_string(home_xml)
        raw_tree = parser.xml_to_raw_tree()
        
        builder = HierarchyBuilder()
        semantic_tree = builder.build(raw_tree)

        # 3. Save the home screen semantic tree
        tree_dir = Path("storage/screens/trees")
        tree_dir.mkdir(parents=True, exist_ok=True)
        save_tree_to_file(semantic_tree, str(tree_dir / "settings_home.json"))

        # 4. Start systematic exploration of all discovered items
        print("\nStarting systematic exploration...")
        explorer = OrderedExplorer(driver)
        explorer.explore_all(semantic_tree)

        print("\nExploration completed successfully.")

    except Exception as e:
        print(f"\nAn error occurred during execution: {e}")
    finally:
        if driver:
            manager.stop_driver(driver)
            print("\nDriver session closed.")

if __name__ == "__main__":
    main()
