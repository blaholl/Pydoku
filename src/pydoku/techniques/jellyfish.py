import itertools as it
from collections.abc import Generator, Iterable
from functools import cache
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import Orient
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


@cache
class Jellyfish(Technique):
    def __init__(self, cells: list[Cell], solutions: list[int], orient: Orient) -> None:
        super().__init__(cells)
        self.cells: list[Cell] = list(cells)
        self.solutions: Iterable[int] = solutions
        self.orient: Orient = orient

    def __call__(self) -> Generator[Result]:
        for i in self.solutions:
            if self.orient == Orient.ROW:
                yield from self.process_row_wise(i)
            else:
                yield from self.process_col_wise(i)

        yield NoOp()

    def process_row_wise(self, i: int) -> Generator[Result, None, NoOp]:
        sort_dict = {}
        filtered: dict[int, list[Cell]] = {}
        can_cells = [c for c in self.cells if i in c]
        container = set(mi.flatten(c.sightline.row.open for c in can_cells))

        filtered = mi.map_reduce(
            mi.filter_map(lambda x: x if i in x else None, container),
            keyfunc=lambda x: x.row,
            valuefunc=lambda x: x.col,
        )

        if not filtered:
            return NoOp()

        for k, v in filtered.items():
            if len(v) in [2, 3, 4]:
                sort_dict[k] = v

        if not sort_dict:
            return NoOp()

        sort_sets = list(it.combinations(sort_dict.values(), r=4))
        candidates: dict[int, list[int]] = {}
        for s in sort_sets:
            if len(set(mi.flatten(s))) != 4:
                continue
            candidates = {k: list(v) for k, v in sort_dict.items() if set(v) <= set(mi.flatten(s))}

        if not candidates:
            return NoOp()

        exclusion_candidates: set[Cell] = set()
        for c in self.cells:
            if i in c and c.row not in candidates and c.col in set(mi.flatten(candidates.values())):
                exclusion_candidates.add(c)

        if not exclusion_candidates:
            return NoOp()

        yield Excluded(exclusion_candidates, {i})

    def process_col_wise(self, i: int) -> Generator[Result, None, NoOp]:
        sort_dict = {}
        filtered: dict[int, list[Cell]] = {}
        can_cells = [c for c in self.cells if i in c]
        container = set(mi.flatten(c.sightline.col.open for c in can_cells))

        filtered = mi.map_reduce(
            mi.filter_map(lambda x: x if i in x else None, container),
            keyfunc=lambda x: x.col,
            valuefunc=lambda x: x.row,
        )

        if not filtered:
            return NoOp()

        for k, v in filtered.items():
            if len(v) in [2, 3, 4]:
                sort_dict[k] = v

        if not sort_dict:
            return NoOp()

        sort_sets = list(it.combinations(sort_dict.values(), r=4))
        candidates: dict[int, list[int]] = {}
        for s in sort_sets:
            if len(set(mi.flatten(s))) != 4:
                continue
            candidates = {k: list(v) for k, v in sort_dict.items() if set(v) <= set(mi.flatten(s))}

        if not candidates:
            return NoOp()

        exclusion_candidates: set[Cell] = set()
        for c in self.cells:
            if i in c and c.col not in candidates and c.row in set(mi.flatten(candidates.values())):
                exclusion_candidates.add(c)

        if not exclusion_candidates:
            return NoOp()

        yield Excluded(exclusion_candidates, {i})
