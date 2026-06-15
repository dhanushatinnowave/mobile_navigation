# Navigation Design

This document details the scrolling and exploration strategies used to navigate the Android Settings app.

## Scrolling Logic

### swipe_to_top
Located in `utils/scroll.py`. This is used during initialization. It repetitively performs a `swipe_down` (dragging content downwards) until the UI stabilizes (detected by comparing the page source before and after the swipe). This ensures a deterministic starting point for crawling.

### Directional Scrolling (smart_locate_node)
In `core/navigation/explorer.py`, the `smart_locate_node` function uses metadata gathered during the crawl phase to optimize movement:
- **Bounds Analysis**: It calculates the vertical center (centroid) of a target node.
- **Viewport Comparison**:
    - If the centroid is above the screen viewport (Y < 0), it executes `swipe_down`.
    - If the centroid is below the screen viewport (Y > vertical_resolution), it executes `swipe_up`.
- **Search Loop**: It continues swiping until the element is detected within the current screen bounds.

## Exploration Strategy

The `Explorer` follows a strict loop for every unique setting identified:
1. **Locate**: Use `smart_locate_node` to bring the item into view.
2. **Interact**: Click the item.
3. **Capture**: Capture the sub-screen state and save its hierarchy to `storage/screens/trees/<item_name>.json`.
4. **Return**: Call `driver.back()` to return to the parent menu.

## One-Hop Navigation

The current implementation follows a "one-hop" pattern. It starts from a root screen (Settings Home), identifies child transition points (setting items), and visits each one. 

**Current Flow**:
1.  Enter Sub-screen.
2.  Capture current viewport.
3.  Exit Sub-screen.

## Known Flaws & Future Enhancements

The following improvements are planned to make the navigation more robust and comprehensive:

### 1. Full Sub-screen Crawling
- **Problem**: Currently, we only capture the information visible in the immediate viewport when entering a sub-screen.
- **Solution**: Implement the exact same `Crawler` logic used on the home page for every sub-screen. 
- **Process**:
    1.  Upon entering a sub-screen, trigger a complete crawl sequence (incremental swipes).
    2.  Continue scrolling until the end of the sub-page is reached (stabilized UI).
    3.  Once the full semantic tree for that sub-page is built, perform a `swipe_to_top` on that child screen to reset the view.
    4.  Finally, click the back button to return to the root.

### 2. Recursive Home Persistence
- **Problem**: After returning from a sub-screen, the focus on the Home page must be maintained.
- **Solution**: Ensure the `Explorer` continues to track its position in the `settings_home.json` tree accurately. If an item was revealed via scrolling before the "hop," the system must verify its visibility or use `smart_locate_node` to find the next item in the sequence immediately after returning.

### 3. Unified Scroll System
- **Requirement**: The scrolling mechanism for sub-screen exploration must stay consistent with the `Crawler` logic (incremental swipes, anchor detection, and stability checks) to avoid divergent behavior between master and child screens.
## Stability Measures
- **3s Delay**: A sleep period is introduced after driver creation to let the "Android Settings" app load its initial list.
- **Conservative Swipe Margins**: Swipes start/end at 30% and 70% of the screen height to avoid triggering system gestures (like notifications or home gestures).
- **Fast Scroll Speed**: The swipe duration is set to 600ms to balance speed and UI responsiveness.
