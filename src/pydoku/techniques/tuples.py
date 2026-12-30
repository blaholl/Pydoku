"""Module to search for Pointing Tuple and Locked Candidate techniques."""

from collections.abc import Generator
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import Column, Row
from ..utils.logger import set_excluded, set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.containers import Columns, Container, House, Houses, Rows


class LockedCandidate(Technique):
    def __init__(
        self, containers: Columns | Rows, houses: Houses, ctx: dict[str, list[tuple[int]]] | None = None
    ) -> None:
        super().__init__(containers)
        self.containers = containers
        self.houses = houses
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

    def __call__(self) -> Generator[Result, None, NoOp]:
        for container in self.containers:
            counts = {k: v for k, v in container.get_counts().items() if v >= 2}
            if not counts:
                continue

            for k, v in counts.items():
                candidate_cells = [cell for cell in container.open if k in cell]
                if not candidate_cells or self.ctx.get("locked_candidate", candidate_cells):
                    continue

                h: list[int] = [c.house for c in candidate_cells]
                if not mi.all_equal(h):
                    continue
                house: House = self.houses[mi.only(set(h))]
                h_counts = {h_k: h_v for h_k, h_v in house.get_counts().items() if h_v >= 3}

                if h_counts.get(k, 0) <= v:
                    continue

                to_exclude: set[int] = {k}
                exclusion_cells: set[Cell] = {c for c in house.open} - set(candidate_cells)

                if not (exclusion_cells and to_exclude):
                    continue

                set_log(
                    msg=f"{container.__class__.__name__} {container.idx} -> House {house.idx} | {set_excluded(to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                    fn="locked_candidate",
                )
                yield Excluded(exclusion_cells, to_exclude, candidate_cells)

            yield NoOp()


class PointingTuple(Technique):
    def __init__(
        self, container: Container, intersects: list[Container], ctx: dict[str, list[tuple[int]]] | None = None
    ) -> None:
        super().__init__(container)
        self.house = container
        self.intersects = intersects
        self.ctx: dict[str, list[tuple[int]]] = ctx if ctx else {}

    def __call__(self) -> Generator[Result]:
        for container in self.intersects:
            counts = {k: v for k, v in self.house.get_counts().items() if v in [2, 3]}

            if not counts:
                continue

            for k, v in counts.items():
                candidate_cells: list[Cell] = []
                cells = [cell for cell in self.house.open if k in cell]
                if not cells:
                    continue

                one_row, one_col = self.get_container_ids(cells)
                if not (one_row or one_col) or mi.all_equal((one_row, one_col)):
                    continue

                if sum(self.set_groups(k, container.group_by_house())) <= 1:
                    continue

                con_counts = {
                    k: v
                    for k, v in container.get_counts().items()
                    if Policy.is_container_count_ge_house_count(k, v, counts)
                }

                if not con_counts:
                    continue

                if one_row and isinstance(container, Row):
                    candidate_cells = [c for c in self.house.open if k in c and c.row == container.idx]
                elif one_col and isinstance(container, Column):
                    candidate_cells = [c for c in self.house.open if k in c and c.col == container.idx]

                if (
                    not candidate_cells
                    or len(candidate_cells) not in [2, 3]
                    or v > len(candidate_cells)
                    or self.ctx.get("pointing_tuple", candidate_cells)
                ):
                    continue

                to_exclude: set[int] = {k}
                exclusion_cells: set[Cell] = {cell for cell in container.open if k in cell} - set(candidate_cells)

                if not (exclusion_cells and to_exclude):
                    continue

                set_log(
                    f"House {self.house.idx} -> {container.__class__.__name__} {container.idx} | {set_excluded(to_exclude)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
                    fn="pointing_tuple",
                )

                yield Excluded(exclusion_cells, to_exclude, candidate_cells)

            yield NoOp()

    def get_container_ids(self, cells: list[Cell]) -> tuple[bool]:
        row_ids = [c.row for c in cells]
        col_ids = [c.col for c in cells]

        return mi.all_equal(row_ids), mi.all_equal(col_ids)

    def set_groups(self, k: int, groups: dict[int, list[Cell]]) -> list[bool]:
        sets: list[bool] = []
        for group in groups.values():
            sets.append(any(k in c for c in group))

        return sets
