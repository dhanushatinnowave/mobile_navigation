# Execution Prompts for V2 Navigation

Use these prompts to guide the implementation of the Phase 2 plan.

## Prompt 1: Implementing Sub-Screen Crawling
"Modify `core/navigation/explorer.py` to use the `Crawler` for sub-screens. 
1. Import `Crawler` into `Explorer`.
2. In `explore_sub_screens`, update the sub-screen logic: 
   - After clicking an element, create a `Crawler` instance for the new screen.
   - Run a full crawl and save the result.
   - Use `swipe_to_top` from `utils.scroll` before calling `driver.back()`. 
3. Ensure the dynamic typing style (no hints) is maintained."

## Prompt 2: Robust Home Return Logic
"Enhance `smart_locate_node` in `core/navigation/explorer.py` to handle returns from sub-screens.
1. Add a check after `driver.back()` to verify if the next target node is currently in the DOM.
2. If not found, use the target's `bounds` from the original `settings_home.json` to decide whether to `swipe_up` or `swipe_down`.
3. If directional swiping doesn't find the element within 3 attempts, perform a full `swipe_to_top` to reset the home view and try again."

## Prompt 3: Scroll Utility Verification
"Review `utils/scroll.py`. Ensure `swipe_up`, `swipe_down`, and `swipe_to_top` do not contain any hardcoded assumptions about the 'Home' page. They must rely strictly on `driver.get_window_size()` to be safe for any screen depth in the Android Settings app."
