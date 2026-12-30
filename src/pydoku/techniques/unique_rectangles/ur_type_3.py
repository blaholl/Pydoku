import itertools as it
from collections.abc import Generator, Iterable
from typing import Any

import more_itertools as mi

from ...objects.cell import Cell
from ...objects.containers import Column, Orient, Row
from ...utils import set_log
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique
from .utils import get_orientation


class UniqueRectangleType3(Technique):
    """Callable class to check for Unique Rectangle Type 3."""

    def __init__(self, containers: list[Row | Column]) -> None:
        super().__init__(containers)
        self.containers: list[Row | Column] = containers

    def __call__(self) -> Generator[Result]:
        for container in self.containers:
            bivals: Iterable[Cell] = [c for c in container if c.bival]

            if not bivals or len(bivals) < 2 or mi.all_unique(bivals, key=lambda x: x.can):
                continue

            for bv1, bv2 in it.combinations(bivals, r=2):
                if bv1 != bv2:
                    continue
                yield from self.type_3(bv1, bv2)

            yield NoOp()

    def type_3(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        t1, t2 = None, None
        orient: Orient = get_orientation(p1, p2)

        if orient == Orient.ROW:
            t1_sl = [
                c
                for c in p1.sightline.col.open
                if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and c.idx not in [p1.idx, p2.idx]
            ]
            t2_sl = [
                c
                for c in p2.sightline.col.open
                if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and c.idx not in [p1.idx, p2.idx]
            ]
        else:
            t1_sl = [
                c
                for c in p1.sightline.row.open
                if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and c.idx not in [p1.idx, p2.idx]
            ]
            t2_sl = [
                c
                for c in p2.sightline.row.open
                if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and c.idx not in [p1.idx, p2.idx]
            ]

        if not (t1_sl or t2_sl):
            return NoOp()

        if len(t1_sl) >= 1:
            t1 = mi.first(t1_sl)
        else:
            return NoOp()

        if len(t2_sl) >= 1:
            t2 = mi.first(t2_sl)
        else:
            return NoOp()

        for t1, t2 in it.combinations(it.chain.from_iterable([t1_sl, t2_sl]), r=2):
            target_group = [p1, p2, t1, t2]

            if not t1.shares_house(t2) and (t1.shares_col(t2) or t1.shares_row(t2)):
                continue

            diff = (set(t1.can) | set(t2.can)) - (set(p1.can) | set(p2.can))

            if any(p for p in diff if p in [p1.can, p2.can]):
                continue

            if (
                len({p1.row, p1.row, t1.row, t2.row}) != 2
                or len({p1.col, p2.col, t1.col, t2.col}) != 2
                or len({p1.house, p2.house, t1.house, t2.house}) != 2
            ):
                continue

            if len(target_group) != 4:
                continue

            yield from self.search_sightlines(orient, p1, t1, target_group, diff)
            yield from self.search_house(p1, t1, target_group, diff)

    def search_sightlines(
        self, orient: Orient, p1: Cell, t1: Cell, target_group: list[Cell], diff: set[int]
    ) -> Generator[Excluded, Any, NoOp | None]:
        if orient == Orient.ROW:
            t_sl = [c for c in t1.sightline.row.open if c not in target_group]
        else:
            t_sl = [c for c in t1.sightline.col.open if c not in target_group]

        nums = sorted(diff)

        if len(nums) == 1:
            exclusion_cells = {c for c in t_sl if c not in target_group}
            if not exclusion_cells:
                return NoOp()

            yield Excluded(exclusion_cells, nums)

        if len(nums) == 2:
            match = [c for c in t_sl if c.can == sorted(nums)]

            if match:
                exclusion_cells = {c for c in t_sl if c not in mi.flatten([target_group, match])}
                if not exclusion_cells:
                    return NoOp()

                yield Excluded(exclusion_cells, nums)

        nums = list(
            (
                set(
                    mi.flatten(
                        c.can for c in t_sl if any(i in c.can for i in diff) and not any(i in c.can for i in p1.can)
                    )
                )
                | diff
            )
            - set(p1.can)
        )

        if len(nums) not in [2, 3, 4]:
            return NoOp()

        candidate_cells: set[Cell] = set()
        for cell in t_sl:
            if not set(cell.can) <= set(nums):
                continue

            candidate_cells.add(cell)

        if not candidate_cells:
            return NoOp()

        if len(candidate_cells) != len(nums) - 1:
            return NoOp()

        exclusion_cells = {c for c in t_sl if c not in mi.flatten([target_group, candidate_cells])}

        if not exclusion_cells:
            return NoOp()

        set_log(
            msg=f"{', '.join(str(i) for i in nums)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
            fn="unique_rectangle_type_3",
        )

        yield Excluded(exclusion_cells, nums)

    def search_house(
        self, p1: Cell, t1: Cell, target_group: list[Cell], diff: set[int]
    ) -> Generator[Excluded, Any, NoOp | None]:
        t_sl = [c for c in t1.sightline.house.open if c not in target_group]

        nums = sorted(diff)
        if len(nums) == 1:
            exclusion_cells = {c for c in t_sl if c not in target_group}
            if not exclusion_cells:
                return NoOp()

            yield Excluded(exclusion_cells, nums)

        if len(nums) == 2:
            match = [c for c in t_sl if c.can == sorted(nums)]

            if match:
                exclusion_cells = {c for c in t_sl if c not in mi.flatten([target_group, match])}
                if not exclusion_cells:
                    return NoOp()

                yield Excluded(exclusion_cells, nums)

        nums = list(
            (
                set(
                    mi.flatten(
                        c.can for c in t_sl if any(i in c.can for i in diff) and not any(i in c.can for i in p1.can)
                    )
                )
                | diff
            )
            - set(p1.can)
        )

        if len(nums) not in [2, 3, 4]:
            return NoOp()

        candidate_cells: set[Cell] = set()
        for cell in t_sl:
            if not set(cell.can) <= set(nums):
                continue

            candidate_cells.add(cell)

        if not candidate_cells:
            return NoOp()

        if len(candidate_cells) != len(nums) - 1:
            return NoOp()

        exclusion_cells = {c for c in t_sl if c not in mi.flatten([target_group, candidate_cells])}

        if not exclusion_cells:
            return NoOp()

        set_log(
            msg=f"{', '.join(str(i) for i in nums)}\n\t{'\n\t'.join(repr(c) for c in candidate_cells)}",
            fn="unique_rectangle_type_3",
        )

        yield Excluded(exclusion_cells, nums)
