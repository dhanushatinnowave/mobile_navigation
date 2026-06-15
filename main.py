import time
from pathlib import Path

from core.driver.appium_manager import (
    AppiumManager,
)

from core.hierarchy.builder import (
    HierarchyBuilder,
)

from core.hierarchy.parser import (
    XMLParser,
)

from core.navigation.crawler import OneHopCrawler
from core.navigation.ordered_explorer import OrderedExplorer
from utils.io import (
    save_tree_to_file,
)

from utils.scroll import (
    get_last_visible_anchor,
    scroll_using_anchor,
    extract_unique_nodes,
    swipe_up,
    swipe_to_top,
)


def main():

    driver = None

    try:

        session = (
            AppiumManager()
        )

        driver = (
            session.create_driver()
        )

        assert driver is not None, "Failed to create Appium driver"

        # Give the app a moment to stabilize
        print("\nWaiting for app to load...")
        time.sleep(3)

        # Ensure we start at the top before crawling
        print("\nSwiping to top...")
        swipe_to_top(driver)

        print(
            "\nStarting crawl..."
        )

        # ---------------------------------
        # Capture Settings home page once.
        # This will be used for navigation.
        # ---------------------------------

        home_xml = (
            driver.page_source
        )

        unique_keys = set()

        all_nodes = []

        last_xml = ""

        while True:

            current_xml = (
                driver.page_source
            )

            if (
                current_xml
                == last_xml
            ):
                print(
                    "\nXML unchanged. Stopping."
                )
                break

            last_xml = (
                current_xml
            )

            new_nodes = (
                extract_unique_nodes(
                    current_xml,
                    unique_keys,
                )
            )

            all_nodes.extend(
                new_nodes
            )

            print(
                f"Collected "
                f"{len(new_nodes)} "
                f"new nodes"
            )

            anchor = (
                get_last_visible_anchor(
                    current_xml
                )
            )

            if anchor is None:

                print(
                    "\nNo anchor found."
                )

                break

            print(
                f"Anchor => "
                f"{anchor['text']}"
            )

            scroll_using_anchor(
                driver,
                anchor,
            )

        storage_dir = Path(
            "storage/screens"
        )

        tree_dir = (
            storage_dir
            / "trees"
        )

        tree_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        # ---------------------------------
        # Build tree from ORIGINAL
        # Settings home page.
        # ---------------------------------

        parser = (
            XMLParser.from_xml_string(
                home_xml
            )
        )

        raw_tree = (
            parser.xml_to_raw_tree()
        )

        builder = (
            HierarchyBuilder()
        )

        semantic_tree = (
            builder.build(
                raw_tree
            )
        )

        save_tree_to_file(
            semantic_tree,
            str(
                tree_dir
                / "settings_home.json"
            ),
        )

        # Reset home view to top before starting exploration
        print("\nResetting Home view to top...")
        swipe_to_top(driver)


        # ---------------------------------
        # Systematically explore all items
        # ---------------------------------

        explorer = OrderedExplorer(driver)

        explorer.explore_all(semantic_tree)

        print(
            "\nFinished."
        )

    finally:

        if (
            driver is not None
        ):

            session.stop_driver(
                driver
            )

            print(
                "\nDriver closed."
            )

            
if __name__ == "__main__":
    main()