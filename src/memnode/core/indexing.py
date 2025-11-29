# memnode/core/indexing.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Set, Tuple, Any

from memnode.core.state import GraphState
from memnode.core.node import Node
from memnode.core.edge import Edge


# ------------------------------------------------------------
# Label Index
# ------------------------------------------------------------

@dataclass(frozen=True)
class LabelIndex:
    """
    Maps label -> set[node_id]
    Immutable snapshot of label membership.
    """
    index: Dict[str, Set[int]]

    @staticmethod
    def build(state: GraphState) -> "LabelIndex":
        idx: Dict[str, Set[int]] = {}

        for nid, node in state.nodes.items():
            for label in node.labels:
                idx.setdefault(label, set()).add(nid)

        return LabelIndex(index=idx)

    def with_node(self, node: Node) -> "LabelIndex":
        new_index = {label: set(ids) for label, ids in self.index.items()}

        for label in node.labels:
            new_index.setdefault(label, set()).add(node.id)

        return LabelIndex(new_index)

    def without_node(self, node_id: int, node: Node) -> "LabelIndex":
        new_index = {label: set(ids) for label, ids in self.index.items()}

        for label in node.labels:
            if node_id in new_index.get(label, ()):
                new_index[label].remove(node_id)
                if not new_index[label]:
                    del new_index[label]

        return LabelIndex(new_index)

    def query(self, label: str) -> Set[int]:
        return self.index.get(label, set())


# ------------------------------------------------------------
# Property Index
# ------------------------------------------------------------

@dataclass(frozen=True)
class PropertyIndex:
    """
    Maps (key, value) -> set[node_id]
    Useful for fast filtering operations.
    """
    index: Dict[Tuple[str, Any], Set[int]]

    @staticmethod
    def build(state: GraphState) -> "PropertyIndex":
        idx: Dict[Tuple[str, Any], Set[int]] = {}

        for nid, node in state.nodes.items():
            for key, value in node.properties.items():
                idx.setdefault((key, value), set()).add(nid)

        return PropertyIndex(index=idx)

    def with_node(self, node: Node) -> "PropertyIndex":
        new_index = {kv: set(ids) for kv, ids in self.index.items()}

        for key, value in node.properties.items():
            new_index.setdefault((key, value), set()).add(node.id)

        return PropertyIndex(new_index)

    def without_node(self, node_id: int, node: Node) -> "PropertyIndex":
        new_index = {kv: set(ids) for kv, ids in self.index.items()}

        for key, value in node.properties.items():
            bucket = new_index.get((key, value))
            if bucket and node_id in bucket:
                bucket.remove(node_id)
                if not bucket:
                    del new_index[(key, value)]

        return PropertyIndex(new_index)

    def query(self, key: str, value: Any) -> Set[int]:
        return self.index.get((key, value), set())


# ------------------------------------------------------------
# Edge Type Index
# ------------------------------------------------------------

@dataclass(frozen=True)
class EdgeTypeIndex:
    """
    Maps edge_type -> set[edge_id]
    """
    index: Dict[str, Set[int]]

    @staticmethod
    def build(state: GraphState) -> "EdgeTypeIndex":
        idx: Dict[str, Set[int]] = {}

        for eid, edge in state.edges.items():
            idx.setdefault(edge.type, set()).add(eid)

        return EdgeTypeIndex(idx)

    def with_edge(self, edge: Edge) -> "EdgeTypeIndex":
        new_index = {t: set(ids) for t, ids in self.index.items()}

        new_index.setdefault(edge.type, set()).add(edge.id)

        return EdgeTypeIndex(new_index)

    def without_edge(self, edge_id: int, edge: Edge) -> "EdgeTypeIndex":
        new_index = {t: set(ids) for t, ids in self.index.items()}

        bucket = new_index.get(edge.type)
        if bucket:
            bucket.remove(edge_id)
            if not bucket:
                del new_index[edge.type]

        return EdgeTypeIndex(new_index)

    def query(self, edge_type: str) -> Set[int]:
        return self.index.get(edge_type, set())
