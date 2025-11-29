# memnode/core/edge.py

from __future__ import annotations
from dataclasses import dataclass

from memnode.types import PropertyMap, EdgeType

@dataclass(frozen=True)
class Edge:
    id: int
    src: int
    dst: int
    type: EdgeType
    properties: PropertyMap
