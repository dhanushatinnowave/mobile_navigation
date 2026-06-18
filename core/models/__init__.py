"""
Name: __init__.py
Description: Public API for core models.
Used by: Throughout the project
"""

from core.models.semantic_node import SemanticNode
from core.models.persisted_node import PersistedNode

__all__ = ["SemanticNode", "PersistedNode"]
