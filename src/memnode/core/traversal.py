from __future__ import annotations

from collections import deque
from typing import (
    Iterable, List, Dict, Optional, Callable, Tuple
)

from memnode.errors import NodeNotFound
from memnode.core.state import GraphState
from memnode.core.edge import Edge


# =============================================================================
# Basic adjacency helpers
# =============================================================================

def neighbors(state: GraphState, node_id: int) -> Iterable[int]:
    """
    Outgoing neighbors (directed edges).
    """
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.outgoing.get(node_id, ()):
        yield state.edges[edge_id].dst


def neighbors_with_edges(state: GraphState, node_id: int) -> Iterable[Tuple[int, Edge]]:
    """
    Like neighbors(), but returns (dst_id, Edge) tuples.
    """
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.outgoing.get(node_id, ()):
        edge = state.edges[edge_id]
        yield (edge.dst, edge)


def incoming_neighbors(state: GraphState, node_id: int) -> Iterable[int]:
    """
    Nodes that have edges INTO node_id.
    """
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.incoming.get(node_id, ()):
        yield state.edges[edge_id].src


def edges_from(state: GraphState, node_id: int) -> Iterable[Edge]:
    """
    Outgoing edges.
    """
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.outgoing.get(node_id, ()):
        yield state.edges[edge_id]


def edges_to(state: GraphState, node_id: int) -> Iterable[Edge]:
    """
    Incoming edges.
    """
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.incoming.get(node_id, ()):
        yield state.edges[edge_id]


def walk_out(state: GraphState, node_id: int) -> Iterable[int]:
    """
    One-hop outward traversal (same as neighbors).
    """
    return neighbors(state, node_id)


def walk_in(state: GraphState, node_id: int) -> Iterable[int]:
    """
    One-hop inward traversal.
    """
    return incoming_neighbors(state, node_id)


def walk_undirected(state: GraphState, node_id: int) -> Iterable[int]:
    """
    Treat the graph as undirected for one-hop traversal.
    """
    seen = set()
    for n in neighbors(state, node_id):
        if n not in seen:
            seen.add(n)
            yield n
    for n in incoming_neighbors(state, node_id):
        if n not in seen:
            seen.add(n)
            yield n


# =============================================================================
# Filtering helpers
# =============================================================================

def neighbors_where(
    state: GraphState,
    node_id: int,
    predicate: Callable[[Edge], bool],
) -> Iterable[int]:
    """
    Yield outgoing neighbors whose edges match the predicate.
    """
    for edge in edges_from(state, node_id):
        if predicate(edge):
            yield edge.dst


def edges_from_where(
    state: GraphState,
    node_id: int,
    predicate: Callable[[Edge], bool],
) -> Iterable[Edge]:
    """
    Outgoing edges filtered by a predicate.
    """
    for e in edges_from(state, node_id):
        if predicate(e):
            yield e


def edges_to_where(
    state: GraphState,
    node_id: int,
    predicate: Callable[[Edge], bool],
) -> Iterable[Edge]:
    """
    Incoming edges filtered by a predicate.
    """
    for e in edges_to(state, node_id):
        if predicate(e):
            yield e


def edges_between(
    state: GraphState,
    a: int,
    b: int,
    bidirectional: bool = True,
) -> List[Edge]:
    """
    Return edges that connect a ↔ b.

    bidirectional=True matches both directions (recommended for
    undirected-like topologies such as router PtP links).
    """
    result = []

    # a -> b
    for e in edges_from(state, a):
        if e.dst == b:
            result.append(e)

    if bidirectional:
        for e in edges_from(state, b):
            if e.dst == a:
                result.append(e)

    return result


# =============================================================================
# BFS Traversal
# =============================================================================

def bfs(
    state: GraphState,
    start: int,
    max_depth: Optional[int] = None,
) -> List[int]:
    """
    Standard BFS from a starting node.
    Returns in BFS order.
    """
    if start not in state.nodes:
        raise NodeNotFound(start)

    visited = set()
    result = []
    queue = deque([(start, 0)])

    while queue:
        node, depth = queue.popleft()
        if node in visited:
            continue

        visited.add(node)
        result.append(node)

        if max_depth is not None and depth >= max_depth:
            continue

        for nxt in neighbors(state, node):
            if nxt not in visited:
                queue.append((nxt, depth + 1))

    return result


def bfs_where(
    state: GraphState,
    start: int,
    edge_filter: Optional[Callable[[Edge], bool]] = None,
    max_depth: Optional[int] = None,
) -> List[int]:
    """
    BFS but only traverse edges that satisfy edge_filter.
    """
    if start not in state.nodes:
        raise NodeNotFound(start)

    visited = set()
    result = []
    queue = deque([(start, 0)])

    while queue:
        node, depth = queue.popleft()
        if node in visited:
            continue

        visited.add(node)
        result.append(node)

        if max_depth is not None and depth >= max_depth:
            continue

        if edge_filter:
            neighbors_iter = neighbors_where(state, node, edge_filter)
        else:
            neighbors_iter = neighbors(state, node)

        for nxt in neighbors_iter:
            if nxt not in visited:
                queue.append((nxt, depth + 1))

    return result


# =============================================================================
# DFS Traversal
# =============================================================================

def dfs(
    state: GraphState,
    start: int,
    max_depth: Optional[int] = None,
) -> List[int]:
    """
    Depth-first pre-order traversal.
    """
    if start not in state.nodes:
        raise NodeNotFound(start)

    visited = set()
    result = []

    def _visit(node: int, depth: int):
        if node in visited:
            return
        visited.add(node)
        result.append(node)

        if max_depth is not None and depth >= max_depth:
            return

        for nxt in neighbors(state, node):
            _visit(nxt, depth + 1)

    _visit(start, 0)
    return result


# =============================================================================
# Shortest Paths
# =============================================================================

def shortest_path_bfs(
    state: GraphState,
    start: int,
    goal: int,
) -> Optional[List[int]]:
    """
    Unweighted shortest path using BFS.
    """
    if start not in state.nodes:
        raise NodeNotFound(start)
    if goal not in state.nodes:
        raise NodeNotFound(goal)

    if start == goal:
        return [start]

    queue = deque([start])

    # Explicit annotation so basedpyright knows values may be int or None
    came_from: Dict[int, Optional[int]] = {start: None}

    while queue:
        node = queue.popleft()

        for nxt in neighbors(state, node):
            if nxt not in came_from:
                came_from[nxt] = node
                queue.append(nxt)

                if nxt == goal:
                    # reconstruct path without appending Optional[int]
                    out: List[int] = [goal]
                    parent = came_from[goal]

                    while parent is not None:
                        out.append(parent)
                        parent = came_from[parent]

                    out.reverse()
                    return out

    return None


def shortest_path_dijkstra(
    state: GraphState,
    start: int,
    goal: int,
    weight_fn: Callable[[Edge], float],
) -> Optional[List[int]]:
    """
    Weighted shortest path using Dijkstra.
    weight_fn(edge) -> cost
    """
    if start not in state.nodes:
        raise NodeNotFound(start)
    if goal not in state.nodes:
        raise NodeNotFound(goal)

    import heapq

    dist: Dict[int, float] = {start: 0.0}

    # Explicit annotation (Optional[int])
    prev: Dict[int, Optional[int]] = {start: None}

    pq: List[Tuple[float, int]] = [(0.0, start)]

    while pq:
        cost, node = heapq.heappop(pq)

        if node == goal:
            # Reconstruct without appending Optional[int]
            path: List[int] = [goal]
            parent = prev[goal]

            while parent is not None:
                path.append(parent)
                parent = prev[parent]

            path.reverse()
            return path

        if cost > dist.get(node, float("inf")):
            continue

        for (_, edge) in neighbors_with_edges(state, node):
            w = weight_fn(edge)
            new_cost = cost + w
            dst = edge.dst

            if new_cost < dist.get(dst, float("inf")):
                dist[dst] = new_cost
                prev[dst] = node
                heapq.heappush(pq, (new_cost, dst))

    return None


# =============================================================================
# Label-filtered queries
# =============================================================================

def neighbors_by_label(
    state: GraphState,
    node_id: int,
    label: str,
) -> List[int]:
    """
    Outgoing neighbors whose node label matches `label`.
    """
    out = []
    for dst in neighbors(state, node_id):
        node = state.nodes[dst]
        if label in node.labels:
            out.append(dst)
    return out


def predecessors_by_label(
    state: GraphState,
    node_id: int,
    label: str,
) -> List[int]:
    """
    Incoming neighbors whose node label matches `label`.
    """
    out = []
    for src in incoming_neighbors(state, node_id):
        node = state.nodes[src]
        if label in node.labels:
            out.append(src)
    return out


def descendants_by_label(
    state: GraphState,
    start: int,
    label: str,
    max_depth: Optional[int] = None,
) -> List[int]:
    """
    BFS outward from start, returning only nodes with the given label.
    """
    result = []
    visited = set()
    queue = deque([(start, 0)])

    while queue:
        node, depth = queue.popleft()

        if node in visited:
            continue
        visited.add(node)

        # Skip the starting node's check (don't include self unless labeled)
        if node != start:
            n = state.nodes[node]
            if label in n.labels:
                result.append(node)

        if max_depth is not None and depth >= max_depth:
            continue

        for nxt in neighbors(state, node):
            if nxt not in visited:
                queue.append((nxt, depth + 1))

    return result
