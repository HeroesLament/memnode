# memnode/serialization/serializer.py

from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Any, Dict

from memnode.core.state import GraphState


class Serializer(ABC):
    """
    Abstract serializer interface.
    Concrete serializers (JSON, CBOR, etc.) must implement this.
    """

    # -------------------------
    # In-memory conversions
    # -------------------------

    @abstractmethod
    def to_snapshot(self, state: GraphState) -> Dict[str, Any]:
        """
        Convert GraphState into a JSON-serializable dict.
        """
        ...

    @abstractmethod
    def from_snapshot(self, data: Dict[str, Any]) -> GraphState:
        """
        Convert a snapshot dict back into a GraphState.
        """
        ...

    # -------------------------
    # IO helpers
    # -------------------------

    @abstractmethod
    def save(self, state: GraphState, path: str) -> None:
        """
        Write serialized state to a file.
        """
        ...

    @abstractmethod
    def load(self, path: str) -> GraphState:
        """
        Load GraphState from a serialized file.
        """
        ...
