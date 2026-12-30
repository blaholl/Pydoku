import itertools as it
from collections.abc import Generator
from functools import reduce
from typing import TYPE_CHECKING

import more_itertools as mi

from ..utils import set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.containers import Container


class NakedTriple(Technique):
    def __init__(self, container: Container, ctx: dict[str, list[tuple[int]]] | None = None) -> None:
        super().__init__(container)
        self.container = container
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

    def __call__(self) -> Generator[Result]:
        groups = [cell for cell in self.container.open if len(cell) in [2, 3]]
        candidate_cells: list[Cell] = []

        for combi in it.combinations(groups, 3):
            target = list(reduce(set.union, [set(c.can) for c in combi]))

            if len(target) != 3:
                continue

            for cell, triple in it.product(groups, [target]):
                if not Policy.is_triple_candidate(cell, triple):
                    continue

                candidate_cells.append(cell)

            if not candidate_cells:
                continue

            if self.ctx.get("naked_triple", candidate_cells):
                continue

            to_exclude: set[int] = set(mi.flatten(c.can for c in candidate_cells))
            exclusion_cells: set[Cell] = {cell for cell in self.container.open} - set(candidate_cells)

            if not (to_exclude and exclusion_cells):
                continue

            set_log(
                msg=f"{', '.join(str(i) for i in to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                fn="naked_triple",
            )

            yield Excluded(exclusion_cells, to_exclude, candidate_cells)

        yield NoOp()


class HiddenTriple(Technique):
    def __init__(self, container: Container, ctx: dict[str, list[tuple[int]]] | None = None) -> None:
        super().__init__(container)
        self.container = container
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

    def __call__(self) -> Generator[Result]:
        candidates: list[int] = []
        counts = self.container.get_counts()

        for k, v in counts.items():
            if v not in [2, 3]:
                continue
            candidates.append(k)

        if not candidates or len(candidates) < 3:
            return NoOp()

        for combi in it.combinations(candidates, 3):
            candidate_cells: list[Cell] = []
            for cell in self.container.open:
                if not Policy.is_intersect_and_subset(combi, cell):
                    continue

                candidate_cells.append(cell)

            if len(candidate_cells) != 3 or self.ctx.get("hidden_triple", candidate_cells):
                continue

            to_exclude: set[int] = set(mi.flatten(set(c.can) - set(combi) for c in candidate_cells))

            if not (to_exclude and candidate_cells):
                continue

            set_log(
                msg=f"{', '.join(str(i) for i in to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                fn="hidden_triple",
            )

            yield Excluded(candidate_cells, to_exclude, candidate_cells)

        yield NoOp()
