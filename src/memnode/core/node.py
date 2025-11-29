# memnode/core/node.py

from __future__ import annotations
from dataclasses import dataclass
from typing import Tuple

from memnode.types import PropertyMap, NodeLabel

@dataclass(frozen=True)
class Node:
    id: int
    labels: Tuple[NodeLabel, ...]
    properties: PropertyMap
