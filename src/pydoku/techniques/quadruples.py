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
            exclusion_cells = [
                cell for cell in self.container.open if cell not in candidate_cells
            ]

            yield Excluded(exclusion_cells, to_exclude)

        yield NoOp()


class HiddenQuadruple(Technique):
    def __init__(self, containers: list[Container]) -> None:
        super().__init__(containers)
        self.containers = containers

    def __call__(self) -> Generator[Result]:
        for container in self.containers:
            counts: dict[int, int] = {
                k: v for k, v in container.get_counts() if v in [2, 3, 4]
            }

            print(counts)
