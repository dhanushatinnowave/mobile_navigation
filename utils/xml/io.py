from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from core.xml_parser import NavigationNode


def create_default_xml_if_not_exists(xml_path: str) -> bool:
    """Create a default XML file if it doesn't exist.
    
    Args:
        xml_path: Path to the XML file
    
    Returns:
        True if file was created, False if it already existed
    """
    xml_file = Path(xml_path)
    
    # Create parent directories if they don't exist
    xml_file.parent.mkdir(parents=True, exist_ok=True)
    
    # If file doesn't exist, create a default empty hierarchy
    if not xml_file.exists():
        default_xml: str = '''<?xml version='1.0' encoding='UTF-8' standalone='yes' ?>
<hierarchy index="0" class="hierarchy" rotation="0" width="1280" height="2856">
  <android.widget.FrameLayout index="0" package="com.android.settings" class="android.widget.FrameLayout" text="" checkable="false" checked="false" clickable="false" enabled="true" focusable="false" focused="false" long-clickable="false" password="false" scrollable="false" selected="false" bounds="[0,0][1280,2856]" displayed="true" a11y-important="true" screen-reader-focusable="false" drawing-order="0" showing-hint="false" text-entry-key="false" dismissable="false" a11y-focused="false" heading="false" live-region="0" context-clickable="false" content-invalid="false" window-id="78">
  </android.widget.FrameLayout>
</hierarchy>'''
        
        with open(xml_path, "w", encoding="utf-8") as f:
            f.write(default_xml)
        print(f"Created default XML file at {xml_path}")
        return True
    
    return False


def save_tree_to_file(tree: NavigationNode, file_path: str) -> None:
    """Save navigation tree to JSON file.
    
    Args:
        tree: NavigationNode tree to save
        file_path: Path where JSON file will be saved
    """
    from core.tree.utils import navigate_to_tree_dict
    
    tree_dict = navigate_to_tree_dict(tree)
    Path(file_path).parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(tree_dict, f, indent=2, ensure_ascii=False)
    print(f"Tree saved to {file_path}")
