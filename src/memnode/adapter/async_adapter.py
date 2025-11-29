from __future__ import annotations
import asyncio
from typing import Optional, List, Callable, Tuple

from memnode.core.state import GraphState
from memnode.core.node import Node
from memnode.core.edge import Edge
from memnode.core import ops
from memnode.core import traversal
from memnode.serialization.serializer import Serializer


class AsyncGraphAdapter:
    """
    Async/await wrapper around the pure functional memnode graph engine.

    This adapter:
      - holds a GraphState internally
      - exposes async methods for all graph operations
      - replaces state immutably on mutations
      - is safe inside otpylib processes
      - works with plain asyncio
    """

    def __init__(self, initial: Optional[GraphState] = None):
        self._state: GraphState = initial or GraphState.empty()
        self._lock = asyncio.Lock()  # protects state replacement


    # =====================================================================
    # Internal helpers
    # =====================================================================

    async def _update_state(self, new_state: GraphState) -> None:
        """
        Replace internal state atomically.
        """
        async with self._lock:
            self._state = new_state

    async def _read_state(self) -> GraphState:
        """
        Get a snapshot of the current state.
        """
        async with self._lock:
            return self._state


    # =====================================================================
    # Node operations
    # =====================================================================

    async def add_node(self, node: Node) -> None:
        state = await self._read_state()
        new_state = ops.add_node(state, node)
        await self._update_state(new_state)

    async def update_node(self, node: Node) -> None:
        state = await self._read_state()
        new_state = ops.update_node(state, node)
        await self._update_state(new_state)

    async def remove_node(self, node_id: int) -> None:
        state = await self._read_state()
        new_state = ops.remove_node(state, node_id)
        await self._update_state(new_state)

    async def get_node(self, node_id: int) -> Node:
        state = await self._read_state()
        return ops.get_node(state, node_id)


    # =====================================================================
    # Edge operations
    # =====================================================================

    async def add_edge(self, edge: Edge) -> None:
        state = await self._read_state()
        new_state = ops.add_edge(state, edge)
        await self._update_state(new_state)

    async def update_edge(self, edge: Edge) -> None:
        state = await self._read_state()
        new_state = ops.update_edge(state, edge)
        await self._update_state(new_state)

    async def remove_edge(self, edge_id: int) -> None:
        state = await self._read_state()
        new_state = ops.remove_edge(state, edge_id)
        await self._update_state(new_state)

    async def get_edge(self, edge_id: int) -> Edge:
        state = await self._read_state()
        return ops.get_edge(state, edge_id)


    # =====================================================================
    # Traversal wrappers (existing)
    # =====================================================================

    async def neighbors(self, node_id: int) -> List[int]:
        state = await self._read_state()
        return list(traversal.neighbors(state, node_id))

    async def bfs(self, start: int, max_depth: Optional[int] = None) -> List[int]:
        state = await self._read_state()
        return traversal.bfs(state, start, max_depth)

    async def dfs(self, start: int, max_depth: Optional[int] = None) -> List[int]:
        state = await self._read_state()
        return traversal.dfs(state, start, max_depth)

    async def shortest_path(self, start: int, goal: int) -> Optional[List[int]]:
        state = await self._read_state()
        return traversal.shortest_path_bfs(state, start, goal)


    # =====================================================================
    # Enhanced Traversal v2 — NEW APIs
    # =====================================================================

    async def neighbors_with_edges(self, node_id: int) -> List[Tuple[int, Edge]]:
        """
        Return list of (neighbor_id, Edge) tuples.
        """
        state = await self._read_state()
        return list(traversal.neighbors_with_edges(state, node_id))

    async def incoming_neighbors(self, node_id: int) -> List[int]:
        """
        Neighbors reachable through incoming edges.
        """
        state = await self._read_state()
        return list(traversal.incoming_neighbors(state, node_id))

    async def edges_between(self, a: int, b: int, bidirectional: bool = True) -> List[Edge]:
        """
        Edges connecting a ↔ b.
        """
        state = await self._read_state()
        return traversal.edges_between(state, a, b, bidirectional)

    async def neighbors_where(
        self,
        node_id: int,
        predicate: Callable[[Edge], bool],
    ) -> List[int]:
        """
        Filter outgoing neighbors by predicate on edge.
        """
        state = await self._read_state()
        return list(traversal.neighbors_where(state, node_id, predicate))

    async def edges_from(self, node_id: int) -> List[Edge]:
        """
        Outgoing edges.
        """
        state = await self._read_state()
        return list(traversal.edges_from(state, node_id))

    async def edges_to(self, node_id: int) -> List[Edge]:
        """
        Incoming edges.
        """
        state = await self._read_state()
        return list(traversal.edges_to(state, node_id))

    async def edges_from_where(
        self,
        node_id: int,
        predicate: Callable[[Edge], bool],
    ) -> List[Edge]:
        """
        Outgoing edges filtered by predicate.
        """
        state = await self._read_state()
        return list(traversal.edges_from_where(state, node_id, predicate))

    async def edges_to_where(
        self,
        node_id: int,
        predicate: Callable[[Edge], bool],
    ) -> List[Edge]:
        """
        Incoming edges filtered by predicate.
        """
        state = await self._read_state()
        return list(traversal.edges_to_where(state, node_id, predicate))

    async def bfs_where(
        self,
        start: int,
        edge_filter: Optional[Callable[[Edge], bool]] = None,
        max_depth: Optional[int] = None,
    ) -> List[int]:
        """
        BFS but only traverse edges matching edge_filter.
        """
        state = await self._read_state()
        return traversal.bfs_where(state, start, edge_filter, max_depth)

    async def shortest_path_dijkstra(
        self,
        start: int,
        goal: int,
        weight_fn: Callable[[Edge], float],
    ) -> Optional[List[int]]:
        """
        Weighted shortest path using Dijkstra.
        """
        state = await self._read_state()
        return traversal.shortest_path_dijkstra(state, start, goal, weight_fn)


    # =====================================================================
    # Snapshot operations
    # =====================================================================

    async def save(self, serializer: Serializer, path: str) -> None:
        state = await self._read_state()
        serializer.save(state, path)

    async def load(self, serializer: Serializer, path: str) -> None:
        new_state = serializer.load(path)
        await self._update_state(new_state)


    # =====================================================================
    # Utility
    # =====================================================================

    async def current_state(self) -> GraphState:
        """
        Return current GraphState snapshot.
        """
        return await self._read_state()

    # ------------------------------------------------------------
    # Label-filtered queries
    # ------------------------------------------------------------

    async def filter_neighbors_by_label(self, node_id: int, label: str) -> List[int]:
        state = await self._read_state()
        return traversal.neighbors_by_label(state, node_id, label)

    async def filter_predecessors_by_label(self, node_id: int, label: str) -> List[Node]:
        state = await self._read_state()
        ids = traversal.predecessors_by_label(state, node_id, label)
        # return actual Node objects
        return [state.nodes[n] for n in ids]

    async def filter_descendants_by_label(
        self,
        start: int,
        label: str,
        max_depth: Optional[int] = None,
    ) -> List[int]:
        state = await self._read_state()
        return traversal.descendants_by_label(state, start, label, max_depth)
