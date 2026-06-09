from __future__ import annotations

from _types.types import Bounds


def parse_bounds(bounds_text: str) -> Bounds:
    """Parse bounds string into tuple of coordinates.
    
    Args:
        bounds_text: Bounds string in format "[x1,y1][x2,y2]"
    
    Returns:
        Tuple of (x1, y1, x2, y2)
    """
    parts = bounds_text.replace("[", "").replace("]", "").split()
    left, right = parts[0], parts[1]
    x1, y1 = map(int, left.split(","))
    x2, y2 = map(int, right.split(","))
    return x1, y1, x2, y2
