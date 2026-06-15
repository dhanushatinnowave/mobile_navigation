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

## Stability Measures
- **3s Delay**: A sleep period is introduced after driver creation to let the "Android Settings" app load its initial list.
- **Conservative Swipe Margins**: Swipes start/end at 30% and 70% of the screen height to avoid triggering system gestures (like notifications or home gestures).
- **Fast Scroll Speed**: The swipe duration is set to 600ms to balance speed and UI responsiveness.
