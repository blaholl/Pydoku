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


class NakedQuadruple(Technique):
    """Iterates over a :class:`Container` to discover a naked quadruple.

    Args:
        container (Container): :class:`Container` with > 6 open :class:`Cell`.

    Yields:
        Excluded: Candidates to exclude and the :class:`Cell` set from which to exclude them.
        NoOp: No operation.
    """

    def __init__(self, container: Container, ctx: dict[str, list[tuple[int]]] | None = None) -> None:
        super().__init__(container)
        self.container = container
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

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

            if not candidate_cells or self.ctx.get("naked_quadruple", candidate_cells):
                continue

            to_exclude: set[int] = set(mi.flatten(c.can for c in candidate_cells))
            exclusion_cells = [cell for cell in self.container.open if cell not in candidate_cells]

            if not (to_exclude and exclusion_cells):
                continue

            set_log(
                msg=f"{', '.join(str(i) for i in to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                fn="naked_quadruple",
            )
            yield Excluded(exclusion_cells, to_exclude, candidate_cells)

        yield NoOp()


class HiddenQuadruple(Technique):
    def __init__(self, container: Container, ctx: dict[str, list[tuple[int]]] | None = None) -> None:
        super().__init__(container)
        self.container = container
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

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

            if len(candidate_cells) != 4 or self.ctx.get("hidden_quadruple", candidate_cells):
                continue

            to_exclude: set[int] = set(mi.flatten(set(c.can) - set(combi) for c in candidate_cells))

            if not (to_exclude and candidate_cells):
                continue

            set_log(
                msg=f"{', '.join(str(i) for i in to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                fn="hidden_quadruple",
            )
            yield Excluded(candidate_cells, to_exclude, candidate_cells)
