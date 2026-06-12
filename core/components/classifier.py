from core.components.registry import COMPONENT_REGISTRY

class ComponentClassifier:
    def classify(self, semantic_node):

        component_class = COMPONENT_REGISTRY.get(
            semantic_node.node_type
        )

        if component_class is None:
            return None

        return component_class(
            **semantic_node.to_dict()
        )
    