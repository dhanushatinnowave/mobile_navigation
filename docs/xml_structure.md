# XML Structure and Parsing

The system transforms raw Android XML into a structured JSON tree for semantic analysis.

## Raw Hierarchy
Appium's `page_source` provides a standard Android layout XML. The `Parser` (`core/hierarchy/parser.py`) iterates through this XML to create `RawNode` objects.

### Key Attributes Captured:
- **class**: The Android widget class (e.g., `android.widget.TextView`, `android.widget.LinearLayout`).
- **resource-id**: The unique ID for the element.
- **text / content-desc**: The visible label.
- **bounds**: Extracted as coordinates and converted into numeric values for positional logic.

## Semantic Classification
During the crawl, nodes are enriched with an `item_type`. The `registry.py` classification logic identifies:
- **setting_item**: Interactive rows in the Settings menu (often `LinearLayout` or `RelativeLayout` with specific IDs).
- **header**: Categories like "Network & internet".
- **search_bar**: The global search widget.

## JSON Representation
The final trees stored in `storage/screens/trees/` follow this structure:
```json
{
  "name": "settings_home",
  "nodes": [
    {
      "text": "Apps",
      "resource_id": "android:id/title",
      "class_name": "android.widget.TextView",
      "item_type": "setting_item",
      "bounds": [0, 800, 1080, 1000]
    }
  ]
}
```
This structure decouples the exploration logic from the live driver, allowing the Explorer to "plan" its path before performing actions.
