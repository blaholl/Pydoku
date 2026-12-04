import itertools as it
from collections.abc import Generator
from functools import reduce
from typing import TYPE_CHECKING

import more_itertools as mi

from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.containers import Container


class NakedQuadruple(Technique):
    """Iterates over a :class:`Container` to discover a naked quadruple.

    Args:
        container (Container): :class:`Container` with > 6 open :class:`Cell`.

    Yields:
        Excluded: Candidates to exclude and the :class:`Cell` set from which to exclude them.
        NoOp: No operation.
    """

    def __init__(self, container: Container) -> None:
        super().__init__(container)
        self.container = container

    def __call__(self) -> Generator[Result]:
        groups = [cell for cell in self.container.open if len(cell) in [2, 3, 4]]
        candidate_cells: list[Cell] = []

        for combi in it.combinations(groups, 4):
            target = list(reduce(set.union, [set(c.can) for c in combi]))

            if len(target) != 4:
                continue

            for cell, quad in it.product(groups, [target]):
                if not Policy.is_quad_candidate(cell, quad):
                    continue

                candidate_cells.append(cell)

            if not candidate_cells:
                continue

            to_exclude: set[int] = set(mi.flatten(c.can for c in candidate_cells))
            exclusion_cells = [cell for cell in self.container.open if cell not in candidate_cells]

            yield Excluded(exclusion_cells, to_exclude)

        yield NoOp()


class HiddenQuadruple(Technique):
    def __init__(self, container: Container) -> None:
        super().__init__(container)
        self.container = container

    def __call__(self) -> Generator[Result]:
        candidates: list[int] = []
        counts = self.container.get_counts()

        for k, v in counts.items():
            if v not in [2, 3, 4]:
                continue
            candidates.append(k)

        if not candidates or len(candidates) < 4:
            return NoOp()

        for combi in it.combinations(candidates, 4):
            candidate_cells: list[Cell] = []
            for cell in self.container.open:
                if not Policy.is_intersect_and_subset(combi, cell):
                    continue

                candidate_cells.append(cell)

            if len(candidate_cells) != 4:
                continue

            to_exclude: set[int] = set(mi.flatten(set(c.can) - set(combi) for c in candidate_cells))

            yield Excluded(candidate_cells, to_exclude)
