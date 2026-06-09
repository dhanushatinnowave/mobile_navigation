"""
Compatibility layer for appium_helpers module.
All functionality has been moved to utils.appium submodule.
This file re-exports for backward compatibility.
"""

from __future__ import annotations

from utils.appium import (
    swipe_up,
    scroll_text_to_top,
    find_scrollable_container,
    scroll_and_capture,
)

__all__ = [
    "swipe_up",
    "scroll_text_to_top",
    "find_scrollable_container",
    "scroll_and_capture",
]


