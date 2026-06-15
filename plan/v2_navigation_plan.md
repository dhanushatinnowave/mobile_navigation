# Phase 2: Comprehensive Navigation Plan

Current limitation: The system only captures the first visible viewport of a sub-screen. 
Goal: Fully crawl every sub-screen using the same logic as the home page, reset the view, and return home.

## 1. Sub-Screen Crawler Integration
- **Refactor `Explorer.capture_sub_screen`**: Instead of a single XML dump, instantiate the `Crawler` within the `Explorer` loop.
- **Workflow for Sub-Screen**:
    1.  **Entry**: Click setting item.
    2.  **Stabilize**: Wait 1-2s for sub-page transition.
    3.  **Crawl**: Run `Crawler.crawl()` on the new screen.
    4.  **Reset**: Call `swipe_to_top()` to move back to the start of the sub-page.
    5.  **Exit**: Call `driver.back()`.

## 2. Dynamic Home Position Tracking
- **Problem**: After `driver.back()`, the home page might have shifted or lost focus.
- **Solution**:
    - Before each "hop", store the current "anchor" (last visible item on home).
    - Upon return, if the target "next item" is not visible, use `smart_locate_node` to scroll until it is found.
    - If `smart_locate_node` fails, perform a `swipe_to_top` on home and re-scan.

## 3. Unified Interaction Layer
- Ensure `utils/scroll.py` functions work identically regardless of depth.
- Standardize the `600ms` swipe duration and `30%/70%` margins across all components.
