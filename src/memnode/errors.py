# memnode/errors.py

class MemnodeError(Exception):
    """Base error for all memnode operations."""

class NodeNotFound(MemnodeError):
    pass

class EdgeNotFound(MemnodeError):
    pass

class InvalidOperation(MemnodeError):
    pass

class SnapshotError(MemnodeError):
    pass
