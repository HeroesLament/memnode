# memnode/core/ops.py

from __future__ import annotations
from dataclasses import replace
from typing import Dict, Set, Iterable

from memnode.errors import (
    NodeNotFound,
    EdgeNotFound,
    InvalidOperation,
)

from .state import GraphState
from .node import Node
from .edge import Edge


# ------------------------------------------------------------
# Internal helpers
# ------------------------------------------------------------

def _copy_outgoing(outgoing: Dict[int, Set[int]]) -> Dict[int, Set[int]]:
    return {nid: set(eids) for nid, eids in outgoing.items()}

def _copy_incoming(incoming: Dict[int, Set[int]]) -> Dict[int, Set[int]]:
    return {nid: set(eids) for nid, eids in incoming.items()}


# ------------------------------------------------------------
# Node operations
# ------------------------------------------------------------

def add_node(state: GraphState, node: Node) -> GraphState:
    if node.id in state.nodes:
        raise InvalidOperation(f"Node {node.id} already exists")

    new_nodes = dict(state.nodes)
    new_nodes[node.id] = node

    new_outgoing = _copy_outgoing(state.outgoing)
    new_incoming = _copy_incoming(state.incoming)

    # ensure adjacency tables exist
    new_outgoing[node.id] = set()
    new_incoming[node.id] = set()

    return replace(
        state,
        nodes=new_nodes,
        outgoing=new_outgoing,
        incoming=new_incoming,
    )


def update_node(state: GraphState, node: Node) -> GraphState:
    if node.id not in state.nodes:
        raise NodeNotFound(node.id)

    new_nodes = dict(state.nodes)
    new_nodes[node.id] = node

    return replace(state, nodes=new_nodes)


def remove_node(state: GraphState, node_id: int) -> GraphState:
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    # remove edges connected to this node
    outgoing_edges = state.outgoing.get(node_id, set())
    incoming_edges = state.incoming.get(node_id, set())

    new_state = state

    for eid in list(outgoing_edges):
        new_state = remove_edge(new_state, eid)

    for eid in list(incoming_edges):
        new_state = remove_edge(new_state, eid)

    # now safe to remove node
    new_nodes = dict(new_state.nodes)
    new_nodes.pop(node_id, None)

    new_outgoing = _copy_outgoing(new_state.outgoing)
    new_incoming = _copy_incoming(new_state.incoming)

    new_outgoing.pop(node_id, None)
    new_incoming.pop(node_id, None)

    return replace(
        new_state,
        nodes=new_nodes,
        outgoing=new_outgoing,
        incoming=new_incoming,
    )


# ------------------------------------------------------------
# Edge operations
# ------------------------------------------------------------

def add_edge(state: GraphState, edge: Edge) -> GraphState:
    if edge.id in state.edges:
        raise InvalidOperation(f"Edge {edge.id} already exists")

    if edge.src not in state.nodes:
        raise NodeNotFound(edge.src)
    if edge.dst not in state.nodes:
        raise NodeNotFound(edge.dst)

    new_edges = dict(state.edges)
    new_edges[edge.id] = edge

    new_outgoing = _copy_outgoing(state.outgoing)
    new_incoming = _copy_incoming(state.incoming)

    new_outgoing.setdefault(edge.src, set()).add(edge.id)
    new_incoming.setdefault(edge.dst, set()).add(edge.id)

    return replace(
        state,
        edges=new_edges,
        outgoing=new_outgoing,
        incoming=new_incoming,
    )


def update_edge(state: GraphState, edge: Edge) -> GraphState:
    if edge.id not in state.edges:
        raise EdgeNotFound(edge.id)

    new_edges = dict(state.edges)
    new_edges[edge.id] = edge

    return replace(state, edges=new_edges)


def remove_edge(state: GraphState, edge_id: int) -> GraphState:
    if edge_id not in state.edges:
        raise EdgeNotFound(edge_id)

    edge = state.edges[edge_id]

    new_edges = dict(state.edges)
    new_edges.pop(edge_id, None)

    new_outgoing = _copy_outgoing(state.outgoing)
    new_incoming = _copy_incoming(state.incoming)

    if edge_id in new_outgoing.get(edge.src, set()):
        new_outgoing[edge.src].remove(edge_id)

    if edge_id in new_incoming.get(edge.dst, set()):
        new_incoming[edge.dst].remove(edge_id)

    return replace(
        state,
        edges=new_edges,
        outgoing=new_outgoing,
        incoming=new_incoming,
    )


# ------------------------------------------------------------
# Read helpers (non-mutating)
# ------------------------------------------------------------

def get_node(state: GraphState, node_id: int) -> Node:
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)
    return state.nodes[node_id]


def get_edge(state: GraphState, edge_id: int) -> Edge:
    if edge_id not in state.edges:
        raise EdgeNotFound(edge_id)
    return state.edges[edge_id]


def neighbors(state: GraphState, node_id: int) -> Iterable[int]:
    """Return dst node ids reachable via outgoing edges."""
    if node_id not in state.nodes:
        raise NodeNotFound(node_id)

    for edge_id in state.outgoing.get(node_id, ()):
        edge = state.edges[edge_id]
        yield edge.dst
