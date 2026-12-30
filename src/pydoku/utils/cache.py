from collections import defaultdict
from collections.abc import Iterable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..objects import Cell


class Cache:
    def __init__(self) -> None:
        self._cache: dict[str, list[tuple[int]]] = defaultdict(list)

    def set(self, technique_name: str, cells: Iterable[Cell]) -> None:
        self._cache[technique_name].append(tuple(sorted(c.idx for c in cells)))

    def get(self, technique_name: str, cells: Iterable[Cell]) -> bool:
        return tuple(sorted(c.idx for c in cells)) in self._cache.get(technique_name, [])
