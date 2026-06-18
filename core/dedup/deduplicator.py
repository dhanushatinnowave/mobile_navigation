"""
Name: deduplicator.py
Description: Centralized deduplication service for tracking unique UI elements.
            Replaces scattered deduplication logic in main.py.
Used by: main.py, core/navigation/ordered_explorer.py
"""

from typing import Optional, Set, Tuple


class Deduplicator:
    """
    Centralizes deduplication logic for the UI crawling process.
    
    Tracks (title, resource_id) pairs to identify unique UI elements.
    Useful for:
    - Full crawl of scrollable screens
    - Avoiding duplicate captures
    - Identifying new items during scrolling
    
    Example:
        dedup = Deduplicator()
        for item in viewport_items:
            if dedup.add(item.title, item.resource_id):
                master_items.append(item)  # Only add if NEW
    """
    
    def __init__(self) -> None:
        """Initialize the deduplicator with empty tracking set."""
        self._seen: Set[Tuple[Optional[str], Optional[str]]] = set()
    
    def add(self, title: Optional[str], resource_id: Optional[str] = None) -> bool:
        """
        Track a (title, resource_id) pair.
        
        Args:
            title: Element title/text
            resource_id: Android resource ID (optional)
        
        Returns:
            True if this is a NEW element, False if we've seen it before.
        
        Example:
            if dedup.add("Network & internet", "com.android.settings:id/item_1"):
                # First time seeing this - add to master list
                master_items.append(item)
        """
        key: Tuple[Optional[str], Optional[str]] = (title, resource_id)
        
        if key in self._seen:
            return False  # Already seen
        
        self._seen.add(key)
        return True  # New element
    
    def reset(self) -> None:
        """Clear all tracking. Use when starting a new crawl."""
        self._seen.clear()
    
    def has_seen(self, title: Optional[str], resource_id: Optional[str] = None) -> bool:
        """Check if a (title, resource_id) pair has been seen before (without adding)."""
        key: Tuple[Optional[str], Optional[str]] = (title, resource_id)
        return key in self._seen
    
    def count(self) -> int:
        """Return the number of unique items tracked."""
        return len(self._seen)
    
    def get_all(self) -> Set[Tuple[Optional[str], Optional[str]]]:
        """Return all tracked (title, resource_id) pairs."""
        return self._seen.copy()
