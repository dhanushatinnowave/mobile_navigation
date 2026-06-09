from __future__ import annotations

import time
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import TYPE_CHECKING, Optional

from appium import webdriver
from appium.options.android import UiAutomator2Options
from config.variables import XML_PATH, TREE_PATH
from core.xml_parser import (
    build_navigation_tree,
    NavigationNode,
    load_xml,
    print_navigation_tree,
    flatten_navigation_nodes,
)
from utils.appium_helpers import swipe_up

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver


def navigate_to_tree_dict(node: NavigationNode) -> dict:
    """Convert NavigationNode to dictionary for JSON serialization."""
    return {
        "tag": node.tag,
        "resource_id": node.resource_id,
        "text": node.text,
        "summary": node.summary,
        "clickable": node.clickable,
        "bounds": node.bounds,
        "depth": node.depth,
        "children": [navigate_to_tree_dict(child) for child in node.children],
    }


def save_tree_to_file(tree: NavigationNode, file_path: str) -> None:
    """Save navigation tree to JSON file."""
    tree_dict = navigate_to_tree_dict(tree)
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(tree_dict, f, indent=2, ensure_ascii=False)
    print(f"Tree saved to {file_path}")


def extract_visible_items(tree: NavigationNode) -> dict[tuple[Optional[str], Optional[str]], NavigationNode]:
    """Extract all visible text and summary pairs with their nodes from tree."""
    items: dict[tuple[Optional[str], Optional[str]], NavigationNode] = {}
    for node in flatten_navigation_nodes(tree):
        if node.text or node.summary:
            key = (node.text, node.summary)
            if key not in items:
                items[key] = node
    return items


def merge_navigation_nodes(nodes_list: list[NavigationNode]) -> NavigationNode:
    """Merge multiple navigation nodes into a single parent node."""
    merged_root = NavigationNode(
        tag="RecyclerView",
        resource_id="com.android.settings:id/recycler_view",
        text=None,
        summary=None,
        clickable=False,
        bounds=None,
        depth=0,
    )
    
    seen_items: set[tuple[Optional[str], Optional[str]]] = set()
    
    for node in nodes_list:
        item_key = (node.text, node.summary)
        if item_key not in seen_items:
            merged_root.add_child(node)
            seen_items.add(item_key)
    
    return merged_root


def scroll_and_capture(
    driver: AppiumWebDriver,
    max_scroll_attempts: int = 5,
    scroll_pause_time: float = 1.0,
) -> NavigationNode:
    """Scroll through screen, capture XMLs, and build comprehensive merged tree.
    
    Args:
        driver: Appium WebDriver instance
        max_scroll_attempts: Maximum number of scroll attempts
        scroll_pause_time: Time to pause between scrolls (seconds)
    
    Returns:
        Complete NavigationNode tree with all visible items merged
    """
    all_nodes: list[NavigationNode] = []
    all_flat_items: dict[tuple[Optional[str], Optional[str]], NavigationNode] = {}
    
    try:
        # Scroll to top first
        print("Scrolling to top of screen...")
        for _ in range(max_scroll_attempts):
            try:
                swipe_up(driver, resource_id=None, duration_ms=500)
                time.sleep(0.3)
            except Exception as e:
                print(f"Could not scroll further up: {e}")
                break
        
        time.sleep(scroll_pause_time)
        
        # Initial capture at top
        print("Capturing XML from top of screen...")
        xml: str = driver.page_source
        
        # Build tree from top
        root_elem = load_xml(XML_PATH) if Path(XML_PATH).exists() else None
        if root_elem is None:
            # Write to temporary location to parse
            temp_xml_path = str(Path(XML_PATH).parent / ".temp_homepage.xml")
            with open(temp_xml_path, "w", encoding="utf-8") as f:
                f.write(xml)
            current_tree = build_navigation_tree(xml_root=load_xml(temp_xml_path))
            Path(temp_xml_path).unlink()
        else:
            root_elem = ET.fromstring(xml)
            current_tree = build_navigation_tree(xml_root=root_elem)
        
        visible_items = extract_visible_items(current_tree)
        all_flat_items.update(visible_items)
        all_nodes.extend(visible_items.values())
        print(f"Captured {len(visible_items)} items from top")
        
        # Scroll down and capture incrementally
        for scroll_attempt in range(max_scroll_attempts):
            print(f"\nScroll attempt {scroll_attempt + 1}/{max_scroll_attempts}...")
            
            # Perform scroll
            swipe_up(driver, resource_id="com.android.settings:id/recycler_view", duration_ms=500)
            time.sleep(scroll_pause_time)
            
            # Capture XML
            xml = driver.page_source
            
            # Build tree from current scroll position
            try:
                root_elem = ET.fromstring(xml)
                new_tree = build_navigation_tree(xml_root=root_elem)
                new_visible_items = extract_visible_items(new_tree)
                
                # Check for new items
                new_items_count = 0
                for item_key, node in new_visible_items.items():
                    if item_key not in all_flat_items:
                        all_flat_items[item_key] = node
                        all_nodes.append(node)
                        new_items_count += 1
                
                print(f"Total items found: {len(all_flat_items)}, New items in this scroll: {new_items_count}")
                
                if new_items_count == 0 and scroll_attempt > 0:
                    print("No new items found. Stopping scroll.")
                    break
                    
            except Exception as e:
                print(f"Error building tree from scroll {scroll_attempt}: {e}")
                continue
        
        # Build and save merged tree
        print("\nBuilding comprehensive merged tree from all scroll positions...")
        merged_tree = merge_navigation_nodes(all_nodes)
        
        # Save as JSON tree
        tree_file_path = str(Path(TREE_PATH) / "Homepage_tree.json")
        save_tree_to_file(merged_tree, tree_file_path)
        
        return merged_tree
        
    except Exception as e:
        print(f"Error during scroll and capture: {e}")
        raise


def main() -> None:
    """Main execution function."""
    options: UiAutomator2Options = UiAutomator2Options().load_capabilities({
        "platformName": "Android",
        "appium:automationName": "UiAutomator2",
        "appium:deviceName": "emulator-5554",
        "appium:platformVersion": "16",
        "appium:appPackage": "com.android.settings",
        "appium:appActivity": ".Settings"
    })

    driver: AppiumWebDriver = webdriver.Remote(
        "http://127.0.0.1:4723",
        options=options
    )

    try:
        # Scroll through screen and capture all XMLs
        print("Starting scroll and capture process...")
        navigation_tree: NavigationNode = scroll_and_capture(driver, max_scroll_attempts=5)
        
        # Capture final XML and save as Homepage.xml
        print("\nCapturing final XML state...")
        final_xml: str = driver.page_source
        with open(XML_PATH, "w", encoding="utf-8") as f:
            f.write(final_xml)
        print(f"Updated {XML_PATH}")
        
        # Save the navigation tree
        tree_file_path = str(Path(TREE_PATH) / "Homepage_tree.json")
        save_tree_to_file(navigation_tree, tree_file_path)
        
        # Print tree structure for verification
        print("\n" + "="*80)
        print("Navigation Tree Structure:")
        print("="*80)
        print_navigation_tree(navigation_tree)
        
        # Print summary statistics
        all_nodes = flatten_navigation_nodes(navigation_tree)
        clickable_nodes = [n for n in all_nodes if n.clickable]
        nodes_with_text = [n for n in all_nodes if n.text]
        nodes_with_summary = [n for n in all_nodes if n.summary]
        
        print("\n" + "="*80)
        print("Summary Statistics:")
        print("="*80)
        print(f"Total nodes: {len(all_nodes)}")
        print(f"Clickable nodes: {len(clickable_nodes)}")
        print(f"Nodes with text: {len(nodes_with_text)}")
        print(f"Nodes with summary: {len(nodes_with_summary)}")
        
    finally:
        driver.quit()
        print("\nDriver closed successfully.")


if __name__ == "__main__":
    main()