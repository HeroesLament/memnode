# memnode/core/state.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, Set

from .node import Node
from .edge import Edge

@dataclass(frozen=True)
class GraphState:
    """
    Pure in-memory graph snapshot.
    No mutation; all updates produce new GraphState objects.
    """

    nodes: Dict[int, Node]
    edges: Dict[int, Edge]

    # adjacency
    outgoing: Dict[int, Set[int]]  # NodeId -> EdgeIds
    incoming: Dict[int, Set[int]]  # NodeId -> EdgeIds

    @staticmethod
    def empty() -> "GraphState":
        return GraphState(
            nodes={},
            edges={},
            outgoing={},
            incoming={},
        )
