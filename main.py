from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from appium import webdriver
from appium.options.android import UiAutomator2Options
from config.variables import XML_PATH, TREE_PATH
from core import print_navigation_tree, flatten_navigation_nodes, NavigationNode
from utils.appium import scroll_and_capture
from utils.xml import create_default_xml_if_not_exists, save_tree_to_file

if TYPE_CHECKING:
    from appium.webdriver.webdriver import WebDriver as AppiumWebDriver


def main() -> None:
    """Main execution function."""
    # Ensure XML and tree directories exist, create default XML if needed
    Path(TREE_PATH).mkdir(parents=True, exist_ok=True)
    create_default_xml_if_not_exists(XML_PATH)
    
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