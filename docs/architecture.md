# System Architecture

The Overcomplicated Mobile Navigation Implementation is a tool designed to crawl and explore Android Settings applications using Appium. It builds a semantic JSON representation of the entire settings tree and then uses that tree to systematically visit and capture sub-screens.

## Component Overview

### 1. Driver Management (core/driver/)
- **AppiumManager**: Handles the lifecycle of the Appium session. It connects to `http://127.0.0.1:4723` and configures capabilities for `com.android.settings`.

### 2. Hierarchy Modeling (core/hierarchy/)
- **Parser**: Converts raw XML page sources from Appium into a tree of `RawNode` objects.
- **Node Types**:
    - `RawNode`: A direct mapping of XML elements, capturing attributes like `resource-id`, `text`, and `bounds`.
    - `SemanticNode`: A simplified version of a `RawNode` used for the final JSON tree, containing only necessary metadata and children.

### 3. Navigation Engine (core/navigation/)
- **Crawler**: Performs the "discovery" phase. It swipes through the settings menu, captures unique nodes, and merges them into a single comprehensive tree.
- **Explorer**: Performs the "validation" phase. It takes a built tree, filters for `setting_item` types, and visits each one by scrolling them into view, clicking, and then returning.

### 4. Utilities (utils/)
- **Scroll**: Hardware-level interaction logic using W3C Actions for `swipe_up`, `swipe_down`, and a `swipe_to_top` stabilizer.

## Data Flow

1. **Initialization**: Connect to Appium -> Wait 3s -> Swipe to Top.
2. **Phase 1 (Crawl)**: 
    - Get XML -> Parse to `RawNodes` -> Identify Anchor -> Swipe Up -> Repeat until no new nodes.
    - Save results to `storage/screens/trees/settings_home.json`.
3. **Phase 2 (Explore)**:
    - Load `settings_home.json`.
    - For each item: Determine direction -> Scroll to node -> Click -> Capture Sub-screen -> Driver Back.
