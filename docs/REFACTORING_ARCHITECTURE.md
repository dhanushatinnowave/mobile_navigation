# Mobile Navigation Refactoring - Architecture Proposal

## Executive Summary

This refactoring implements 8 core improvements to create cleaner semantic trees, eliminate noise, centralize logic, and separate runtime from persisted data.

---

## 1. ARCHITECTURE OVERVIEW

### Current Architecture Issues
- **Bloated JSON**: Contains ~7 unnecessary fields (bounds, class, clickable, enabled, resource_id, etc.)
- **Scattered Logic**: Tree walking repeated in multiple files
- **No Deduplication**: Relies on loose string keys in main.py
- **Mixed Concerns**: SemanticNode handles both runtime navigation and persistence
- **No Abstraction**: Nodes created manually, JSON serialization direct

### New Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Runtime Layer                         │
├─────────────────────────────────────────────────────────┤
│ SemanticNode (rich: bounds, resource_id, class, etc)  │
│ - Used for navigation                                  │
│ - Contains location/UI data                            │
└──────────────────┬──────────────────────────────────────┘
                   │
         ┌─────────▼─────────┐
         │ TreeSerializer    │  Converts runtime → persisted
         │ - strips fields   │
         │ - validates       │
         └─────────┬─────────┘
                   │
┌──────────────────▼──────────────────────────────────────┐
│              Persistence Layer (JSON)                  │
├─────────────────────────────────────────────────────────┤
│ PersistedNode (clean: node_type, title, summary only) │
│ - Semantic meaning only                                │
│ - No bounds, class, resource_id                        │
│ - LLM-friendly                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 2. NEW MODULES

### A. `core/models/semantic_node.py`
Runtime representation with all navigation data:
```python
@dataclass
class SemanticNode:
    node_type: str
    title: Optional[str] = None
    summary: Optional[str] = None
    children: List['SemanticNode'] = field(default_factory=list)
    
    # Runtime-only fields (NOT persisted)
    bounds: Optional[str] = None
    resource_id: Optional[str] = None
    class_name: Optional[str] = None
    clickable: bool = False
    enabled: bool = True
```

### B. `core/models/persisted_node.py`
Clean persistence model:
```python
@dataclass
class PersistedNode:
    node_type: str
    title: Optional[str] = None
    summary: Optional[str] = None
    children: List['PersistedNode'] = field(default_factory=list)
```

### C. `core/factory/node_factory.py`
Centralized node creation:
```python
class NodeFactory:
    @staticmethod
    def create_setting(title: str, summary: Optional[str] = None,
                      resource_id: Optional[str] = None) -> SemanticNode: ...
    
    @staticmethod
    def create_screen(title: str = "screen") -> SemanticNode: ...
    
    @staticmethod
    def create_scroll_container(resource_id: Optional[str] = None) -> SemanticNode: ...
```

### D. `core/dedup/deduplicator.py`
Centralized deduplication service:
```python
class Deduplicator:
    def add(self, title: str, resource_id: Optional[str] = None) -> bool:
        """Returns True if this is NEW, False if seen before."""
    
    def reset(self) -> None:
        """Clear all tracking."""
```

### E. `core/traversal/tree_walker.py`
Reusable tree traversal:
```python
class TreeWalker:
    @staticmethod
    def find_nodes(root: SemanticNode, 
                   predicate: Callable[[SemanticNode], bool]) -> List[SemanticNode]: ...
    
    @staticmethod
    def flatten(root: SemanticNode) -> List[SemanticNode]: ...
    
    @staticmethod
    def filter_empty(root: SemanticNode) -> SemanticNode: ...
    
    @staticmethod
    def walk(root: SemanticNode, 
             visitor: Callable[[SemanticNode], None]) -> None: ...
```

### F. `core/serialization/tree_serializer.py`
Serialization abstraction:
```python
class TreeSerializer:
    @staticmethod
    def to_persisted(node: SemanticNode) -> PersistedNode: ...
    
    @staticmethod
    def to_json(node: PersistedNode) -> str: ...
    
    @staticmethod
    def from_json(json_str: str) -> PersistedNode: ...
    
    @staticmethod
    def validate_persisted(node: PersistedNode) -> List[str]: ...
```

---

## 3. GOAL-BY-GOAL IMPLEMENTATION

### Goal 1: Cleaner Semantic Trees
**Change**: Only these fields in PersistedNode:
- `node_type`: component type
- `title`: main label
- `summary`: description
- `children`: nested items

**Remove from persistence**:
- bounds
- class
- clickable
- enabled
- resource_id

**Implementation**: TreeSerializer.to_persisted() strips these fields.

**Before JSON** (current, 43 bytes/item):
```json
{
  "node_type": "setting_item",
  "metadata": {
    "title": "Network & internet",
    "summary": "Mobile, Wi‑Fi, hotspot",
    "resource_id": null,
    "clickable": true,
    "bounds": "[0,726][1280,960]",
    "class": "android.widget.LinearLayout",
    "enabled": true
  },
  "children": []
}
```

**After JSON** (refactored, 18 bytes/item):
```json
{
  "node_type": "setting_item",
  "title": "Network & internet",
  "summary": "Mobile, Wi‑Fi, hotspot",
  "children": []
}
```

**Savings**: ~58% reduction in JSON size per item.

---

### Goal 2: Eliminate Useless Nodes
**Rules** (enforced in HierarchyBuilder):
1. Skip nodes with empty/whitespace title
2. Skip nodes with title == "Unknown Item"
3. Skip purely structural nodes with no text
4. Validate BEFORE adding to tree

**Implementation**:
```python
class HierarchyBuilder:
    def _should_create_node(self, title: Optional[str]) -> bool:
        if not title or not title.strip():
            return False
        if title == "Unknown Item":
            return False
        if title == "Unknown":
            return False
        return True
```

---

### Goal 3: Deduplication
**Strategy**: Centralized Deduplicator service
```python
dedup = Deduplicator()

# In main loop:
for item in viewport_items:
    if dedup.add(item.title, item.resource_id):  # Returns True if NEW
        master_items.append(item)
```

**Key**: Tracks (title, resource_id) pairs globally across entire crawl.

---

### Goal 4: Single Source of Truth
**Pattern**: Use NodeFactory everywhere:
```python
# BAD (scattered, hardcoded):
node = SemanticNode(
    node_type="setting_item",
    metadata={
        "title": title,
        "summary": summary,
        "resource_id": res_id,
        "clickable": True
    }
)

# GOOD (centralized factory):
node = NodeFactory.create_setting(title, summary, resource_id)
```

---

### Goal 5: Runtime vs Persisted Separation
**Pattern**: 
- Runtime: Use SemanticNode (has all fields)
- Persistence: Convert to PersistedNode (clean schema)

```python
# Runtime navigation
runtime_tree: SemanticNode = build_tree(xml)
# ... use bounds, resource_id for clicking ...

# Persistence
persisted_tree: PersistedNode = TreeSerializer.to_persisted(runtime_tree)
json_str: str = TreeSerializer.to_json(persisted_tree)
save(json_str)
```

---

### Goal 6: Reusable Traversal
**Instead of**:
```python
# In main.py
def _get_all_setting_items(node):
    items = []
    if node.node_type == "setting_item":
        items.append(node)
    for child in node.children:
        items.extend(_get_all_setting_items(child))
    return items

# In ordered_explorer.py
def _get_ordered_items(node):
    items = []
    if node.node_type == "setting_item":
        items.append(node)
    for child in node.children:
        items.extend(_get_ordered_items(child))
    return items
```

**Use TreeWalker**:
```python
items = TreeWalker.find_nodes(
    root=semantic_tree,
    predicate=lambda n: n.node_type == "setting_item"
)
```

---

### Goal 7: Factories & Serializers
**NodeFactory examples**:
```python
NodeFactory.create_setting(title="Network", summary="WiFi")
NodeFactory.create_screen(title="Settings Home")
NodeFactory.create_scroll_container()
```

**TreeSerializer examples**:
```python
persisted = TreeSerializer.to_persisted(runtime_node)
json = TreeSerializer.to_json(persisted)
validated_errors = TreeSerializer.validate_persisted(persisted)
```

---

### Goal 8: Improved Maintainability

#### DRY Principle
- ✅ Deduplicator: Replaces duplicate key tracking in main.py
- ✅ NodeFactory: Replaces manual dict construction
- ✅ TreeWalker: Replaces 5+ recursive functions
- ✅ TreeSerializer: Replaces direct asdict() calls

#### SOLID Principle
- **Single Responsibility**:
  - HierarchyBuilder: Transform XML → SemanticNode
  - NodeFactory: Create nodes
  - Deduplicator: Track uniqueness
  - TreeWalker: Traverse trees
  - TreeSerializer: Convert/persist

#### Composition Over Duplication
- Tree traversal logic centralized in TreeWalker
- Node creation logic centralized in NodeFactory
- Serialization logic centralized in TreeSerializer

---

## 4. MIGRATION PATH

### Phase 1: Create New Models & Services (No Breaking Changes)
1. Create `core/models/semantic_node.py`
2. Create `core/models/persisted_node.py`
3. Create `core/factory/node_factory.py`
4. Create `core/dedup/deduplicator.py`
5. Create `core/traversal/tree_walker.py`
6. Create `core/serialization/tree_serializer.py`

### Phase 2: Update Core Modules
1. Update `core/hierarchy/builder.py` to:
   - Use NodeFactory
   - Use _should_create_node() filtering
   
2. Update `main.py` to:
   - Use Deduplicator
   - Use TreeWalker for finding items
   
3. Update `ordered_explorer.py` to:
   - Use TreeWalker.find_nodes()
   - Use TreeSerializer for saving

### Phase 3: Update Serialization
1. Update `utils/io.py` to use TreeSerializer

### Phase 4: Cleanup
1. Remove unused code from scroll.py
2. Mark dead code in crawler.py

---

## 5. EXPECTED OUTCOMES

| Metric | Before | After | Change |
|--------|--------|-------|--------|
| JSON size/item | 43 bytes | 18 bytes | -58% |
| Duplicate entries | Yes | No | ✅ |
| Unknown Item nodes | Yes | No | ✅ |
| Traversal code duplication | 5+ functions | 1 TreeWalker | ✅ |
| Node creation patterns | Scattered dicts | Centralized factory | ✅ |
| Serialization abstraction | Direct asdict | TreeSerializer | ✅ |
| Runtime/Persisted separation | None | Clear | ✅ |

---

## 6. EXAMPLE: Before and After

### Before
```json
{
  "node_type": "screen",
  "metadata": {
    "title": "Settings Home (Full)"
  },
  "children": [
    {
      "node_type": "setting_item",
      "metadata": {
        "title": "Search Settings",
        "summary": null,
        "resource_id": "com.android.settings:id/search_action_bar",
        "clickable": true,
        "bounds": "[48,180][1232,396]",
        "class": "android.widget.LinearLayout",
        "enabled": true
      },
      "children": []
    },
    {
      "node_type": "setting_item",
      "metadata": {
        "title": "Network & internet",
        "summary": "Mobile, Wi‑Fi, hotspot",
        "resource_id": null,
        "clickable": true,
        "bounds": "[0,726][1280,960]",
        "class": "android.widget.LinearLayout",
        "enabled": true
      },
      "children": []
    }
  ]
}
```

### After
```json
{
  "node_type": "screen",
  "title": "Settings Home (Full)",
  "summary": null,
  "children": [
    {
      "node_type": "setting_item",
      "title": "Search Settings",
      "summary": null,
      "children": []
    },
    {
      "node_type": "setting_item",
      "title": "Network & internet",
      "summary": "Mobile, Wi‑Fi, hotspot",
      "children": []
    }
  ]
}
```

**Improvements**:
- ✅ No bounds
- ✅ No resource_id
- ✅ No class
- ✅ No clickable
- ✅ No enabled
- ✅ Flatter structure (fields at top level)
- ✅ Cleaner for LLM reasoning

