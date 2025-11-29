# memnode/types.py

from typing import Any, Mapping, Callable

PropertyMap = Mapping[str, Any]

NodeLabel = str
EdgeType = str

Selector = Callable[[Any], bool]   # for future traversal
