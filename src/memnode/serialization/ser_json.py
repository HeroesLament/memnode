# memnode/serialization/ser_json.py

from __future__ import annotations
import json
from typing import Any, Dict

from memnode.serialization.serializer import Serializer
from memnode.core.state import GraphState
from memnode.core.node import Node
from memnode.core.edge import Edge


class JsonSerializer(Serializer):
    """
    JSON serializer for GraphState.
    Human-readable, portable.
    """

    # ------------------------------------------
    # In-memory conversions
    # ------------------------------------------

    def to_snapshot(self, state: GraphState) -> Dict[str, Any]:
        return {
            "nodes": [
                {
                    "id": n.id,
                    "labels": list(n.labels),
                    "properties": dict(n.properties)
                }
                for n in state.nodes.values()
            ],
            "edges": [
                {
                    "id": e.id,
                    "src": e.src,
                    "dst": e.dst,
                    "type": e.type,
                    "properties": dict(e.properties)
                }
                for e in state.edges.values()
            ],
            "outgoing": {
                str(nid): list(edge_ids)
                for nid, edge_ids in state.outgoing.items()
            },
            "incoming": {
                str(nid): list(edge_ids)
                for nid, edge_ids in state.incoming.items()
            }
        }

    def from_snapshot(self, data: Dict[str, Any]) -> GraphState:
        nodes = {
            n["id"]: Node(
                id=n["id"],
                labels=tuple(n["labels"]),
                properties=n["properties"]
            )
            for n in data["nodes"]
        }

        edges = {
            e["id"]: Edge(
                id=e["id"],
                src=e["src"],
                dst=e["dst"],
                type=e["type"],
                properties=e["properties"]
            )
            for e in data["edges"]
        }

        outgoing = {
            int(nid): set(edge_ids)
            for nid, edge_ids in data["outgoing"].items()
        }

        incoming = {
            int(nid): set(edge_ids)
            for nid, edge_ids in data["incoming"].items()
        }

        return GraphState(
            nodes=nodes,
            edges=edges,
            outgoing=outgoing,
            incoming=incoming,
        )

    # ------------------------------------------
    # IO methods
    # ------------------------------------------

    def save(self, state: GraphState, path: str, indent: int = 2) -> None:
        snap = self.to_snapshot(state)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(snap, f, indent=indent, sort_keys=True)

    def load(self, path: str) -> GraphState:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return self.from_snapshot(data)
