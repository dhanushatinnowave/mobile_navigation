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

from utils.io import (
    save_tree_to_file,
    save_xml_to_file,
)

from utils.scroll import (
    get_last_visible_anchor,
    scroll_using_anchor,
    extract_unique_nodes,
)


def main() -> None:

    driver = None

    try:

        session = (
            AppiumManager()
        )

        driver = (
            session.create_driver()
        )

        print(
            "\nStarting crawl..."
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

            #
            # IMPORTANT:
            #
            # We no longer stop crawling based on
            # scroll_using_anchor() result.
            #
            # The source of truth is XML change.
            #
            scroll_using_anchor(
                driver,
                anchor,
            )

        storage_dir = Path(
            "storage/screens"
        )

        xml_dir = (
            storage_dir
            / "xml"
        )

        tree_dir = (
            storage_dir
            / "trees"
        )

        xml_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        tree_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        merged_xml_path = (
            xml_dir / "home.xml"
        )

        save_xml_to_file(
            last_xml,
            str(merged_xml_path),
        )

        parser = XMLParser(
            str(merged_xml_path)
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
                / "semantic_tree.json"
            ),
        )

        crawler = OneHopCrawler(driver)
        
        crawler.crawl(tree)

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