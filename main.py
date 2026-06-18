"""
Name: main.py
Description: Entry point for the mobile navigation app. Orchestrates driver setup, initial screen capture, and systematic exploration of settings.
            Uses Deduplicator for centralized deduplication.
            Uses TreeWalker for consistent tree traversal.
            Uses TreeSerializer for clean JSON persistence.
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
from core.dedup.deduplicator import Deduplicator
from core.traversal.tree_walker import TreeWalker
from core.serialization.tree_serializer import TreeSerializer
from core.factory.node_factory import NodeFactory
from utils.io import save_tree_to_file
from utils.scroll import swipe_to_top, swipe_up

def main() -> None:
    """
    Main entry point for the mobile navigation application.
    Orchestrates driver setup, performs a full crawl of the home page,
    and then systematic exploration of all discovered items.
    
    Uses:
    - Deduplicator for tracking unique items
    - TreeWalker for finding items in trees
    - TreeSerializer for clean JSON persistence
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
        dedup = Deduplicator()  # Centralized deduplication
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
            # Use TreeWalker instead of custom function
            all_items = TreeWalker.find_nodes(
                root=viewport_tree,
                predicate=lambda n: n.node_type == "setting_item"
            )
            
            new_items_found = 0
            for item in all_items:
                title = item.title
                res_id = item.resource_id
                
                # Use centralized Deduplicator
                if dedup.add(title, res_id):
                    master_items.append(item)
                    new_items_found += 1
            
            print(f"Viewport analyzed. Found {new_items_found} new items. Total: {len(master_items)}")
            
            # Scroll down
            swipe_up(driver)
            time.sleep(1.5)

        # 3. Assemble and Save Master Tree with clean persistence format
        semantic_tree = NodeFactory.create_screen(
            title="Settings Home (Full)",
            children=master_items
        )

        # Convert to persisted format (clean JSON)
        persisted_tree = TreeSerializer.to_persisted(semantic_tree)
        
        tree_dir = Path("storage/screens/trees")
        tree_dir.mkdir(parents=True, exist_ok=True)
        
        # Use TreeSerializer for JSON serialization
        json_str = TreeSerializer.to_json(persisted_tree)
        tree_file = tree_dir / "settings_home.json"
        with open(tree_file, "w", encoding="utf-8") as f:
            f.write(json_str)
        
        print(f"\nFull Home Tree saved with {len(master_items)} unique items.")
        
        # Print statistics
        stats = TreeSerializer.get_stats(persisted_tree)
        print(f"Tree statistics:")
        print(f"  - Total nodes: {stats['total_nodes']}")
        print(f"  - Setting items: {stats['setting_items']}")
        print(f"  - Max depth: {stats['max_depth']}")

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


if __name__ == "__main__":
    main()
