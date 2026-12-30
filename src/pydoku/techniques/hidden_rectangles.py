"""Checks the :class:`Board` for four types of Hidden Rectangles."""

from collections.abc import Generator, Iterable
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import Column, House, Row
from ..utils import set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result, Solved
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


class HiddenRectangleType1(Technique):
    """Callable class to check for Hidden Rectangle Type 1.

    Attributes:
        houses (Iterable[House]): An iteerable of open :class:`House` objects.
    """

    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)
        self._house_index: dict[int, House] = {h.idx: h for h in self.houses}

    def __call__(self) -> Generator[Result]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if len(counts) == 2:
                candidates = list(counts.keys())

            if not candidates:
                continue

            cells: list[Cell] = [c for c in house if any(i in c for i in candidates)]

            if len(cells) != 2:
                continue

            c1, c2 = cells[0], cells[1]
            if not c1.shares_house(c2):
                continue

            if c1.shares_col(c2):
                sl1: list[Cell] = [
                    c for c in c1.sightline.row.open if all([Policy.shares_all_candidates(c, c1.can), c not in cells])
                ]
                sl2: list[Cell] = [
                    c for c in c2.sightline.row.open if all([Policy.shares_all_candidates(c, c2.can), c not in cells])
                ]
            else:
                sl1: list[Cell] = [
                    c for c in c1.sightline.col.open if all([Policy.shares_all_candidates(c, c1.can), c not in cells])
                ]
                sl2: list[Cell] = [
                    c for c in c2.sightline.col.open if all([Policy.shares_all_candidates(c, c2.can), c not in cells])
                ]

            if not (len(sl1) == 1 and len(sl2) == 1):
                continue

            cells2: list[Cell] = sl1 + sl2
            c2_1, c2_2 = cells2

            if not c2_1.shares_house(c2_2):
                continue

            house_2: House = self._house_index.get(c2_1.house, None)

            if not house_2 or house_2 is None:
                continue

            ce2_sightline: Row | Column = None
            if c2_1.shares_col(c2_2):
                ce2_sightline = c2_1.sightline.col
            elif c2_1.shares_row(c2_2):
                ce2_sightline = c2_1.sightline.row
            else:
                continue

            if ce2_sightline:
                counts_2 = [
                    k for k, v in ce2_sightline.get_counts().items() if k in mi.flatten([c1.can, c2.can]) and v > 2
                ]
                if sorted(counts_2) == c1.can:
                    continue

            if not Policy.is_rectangle(c1, c2, c2_1, c2_2):
                continue

            set_log(
                f"{', '.join(str(i) for i in counts_2)}\n\t{c1!r}\n\t{c2!r}\n\t{c2_1!r}\n\t{c2_2!r}",
                fn="hidden_rectangle_type_1",
            )

            yield Excluded(cells2, counts_2)

        yield NoOp()


class HiddenRectangleType2(Technique):
    """Callable class to check for Hidden Rectangle Type 2.

    Attributes:
        houses (Iterable[House]): An iteerable of open :class:`House` objects.
    """

    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

    def __call__(self) -> Generator[Excluded, None, NoOp]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if not counts:
                continue

            for i in counts:
                candidates: list[Cell] = [c for c in house if i in c]
                if len(candidates) != 2:
                    continue

                c1, c2 = candidates[0], candidates[1]
                if c1.shares_row(c2):
                    sl1 = [c for c in c1.sightline.col.open if i in c and c not in candidates]
                    sl2 = [c for c in c2.sightline.col.open if i in c and c not in candidates]
                elif c1.shares_col(c2):
                    sl1 = [c for c in c1.sightline.row.open if i in c and c not in candidates]
                    sl2 = [c for c in c2.sightline.row.open if i in c and c not in candidates]
                else:
                    continue

                if not (len(sl1) == 1 and len(sl2) == 1):
                    continue

                sl_1, sl_2 = mi.only(sl1), mi.only(sl2)

                if not sl_1.shares_house(sl_2):
                    continue

                all_cells: list[Cell] = [c1, c2, sl_1, sl_2]

                if not mi.all_unique(c.idx for c in all_cells):
                    continue

                intersects = set(c1.can).intersection(set(c2.can), set(sl_1.can), set(sl_2.can))
                if len(intersects) != 2:
                    continue

                target = None
                for cell in all_cells:
                    if len(cell) == 2:
                        target, diff = cell, set(cell.can) - {i}

                if not target:
                    continue

                all_sl: set[Cell] = {c for c in target.sightline.row.open + target.sightline.col.open if c in all_cells}

                t_cell = set(all_cells) - all_sl

                if len(t_cell) != 1:
                    continue

                t1 = next(iter(t_cell))

                if (
                    len({sl_1.row, sl_2.row, target.row, t1.row}) != 2
                    or len({sl_1.col, sl_2.col, target.col, t1.col}) != 2
                    or len({sl_1.house, sl_2.house, target.house, t1.house}) != 2
                ) and not any([target.shares_col(t1), target.shares_col(t1)]):
                    continue

                bival = [c for c in {c1, c2, t1, target, sl_1, sl_2} if c.bival]
                if len(bival) != 1:
                    continue

                set_log(
                    f"{', '.join(str(i) for i in diff)}\n\t{c1!r}\n\t{c2!r}\n\t{target!r}\n\t{t1!r}",
                    fn="hidden_rectangle_type_2",
                )

                yield Excluded(t_cell, diff)

            yield NoOp()


class HiddenRectangleType3(Technique):
    """Callable class to check for Hidden Rectangle Type 3.

    Attributes:
        houses (Iterable[House]): An iteerable of open :class:`House` objects.
    """

    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

    def __call__(self) -> Generator[Solved, None, NoOp]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if not counts:
                continue

            for i in counts:
                i: int
                candidates: list[Cell] = [c for c in house if i in c]
                if len(candidates) != 2:
                    continue

                c1, c2 = candidates[0], candidates[1]
                sl1 = {c for c in c1.sightline.col.open if i in c}
                sl2 = {c for c in c1.sightline.row.open if i in c}
                sl3 = {c for c in c2.sightline.col.open if i in c}
                sl4 = {c for c in c2.sightline.row.open if i in c}

                if not all([sl1, sl2, sl3, sl4]):
                    continue

                can_cells = sl1 | sl2 | sl3 | sl4

                if len(can_cells) != 4:
                    continue

                bvcs = sorted({c for c in can_cells if c.bival and i in c}, key=lambda x: x.idx)

                if len(bvcs) != 2:
                    continue

                if bvcs[0] != bvcs[1] or Policy.shares_any(bvcs):
                    continue

                if (
                    len({c1.row, c2.row, bvcs[0].row, bvcs[1].row}) != 2
                    or len({c1.col, c2.col, bvcs[0].col, bvcs[1].col}) != 2
                    or len({c1.house, c2.house, bvcs[0].house, bvcs[1].house}) != 2
                    or any(
                        [
                            (c1.shares_row(bvcs[1]) and c2.shares_row(bvcs[0]))
                            or (c1.shares_col(bvcs[1]) and c2.shares_col(bvcs[0]))
                        ]
                    )
                ):
                    continue

                set_log(
                    # f"{', '.join(c.can for c in bvcs)}\n\t{c1!r}\n\t{c2!r}\n\t{bvcs[0]!r}\n\t{bvcs[1]!r}",
                    msg=f"{', '.join(str(c) for c in bvcs[0].can)}\n\t{c1!r}\n\t{c2!r}\n\t{bvcs[0]!r}\n\t{bvcs[1]!r}",
                    fn="hidden_rectangle_type_3",
                )

                for bvc in bvcs:
                    bvc.solve(i)
                    yield Solved(bvc)

            yield NoOp()


class HiddenRectangleType4(Technique):
    """Callable class to check for Hidden Rectangle Type 4.

    Attributes:
        houses (Iterable[House]): An iteerable of open :class:`House` objects.
    """

    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

    def __call__(self) -> Generator[Excluded, None, NoOp]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if not counts:
                continue

            for i in counts:
                candidates: list[Cell] = [c for c in house if i in c]
                if len(candidates) != 2:
                    continue

                c1, c2 = candidates[0], candidates[1]
                bival = None
                if c1.bival:
                    bival = c1
                elif c2.bival:
                    bival = c2

                if not bival:
                    continue

                b1, b2 = bival.can[0], bival.can[1]
                bival_sl = bival.sightline.row.open + bival.sightline.col.open + [bival]

                b1_c = [
                    c for c in bival_sl if b1 in c and b2 in c and set(c.can) >= set(bival.can) and not c.equals(bival)
                ]

                if len(b1_c) != 2:
                    continue

                bv_c1, bv_c2 = b1_c[0], b1_c[1]

                bv_sl = {c for c in bv_c1.sightline.open} & {c for c in bv_c2.sightline.open}

                corner = {
                    c
                    for c in bv_sl
                    if (c.shares_row(bv_c1) and c.shares_col(bv_c2))
                    or (c.shares_row(bv_c2) and c.shares_col(bv_c1))
                    and c.idx != bival.idx
                } - {bival}

                if len(corner) != 1:
                    continue

                corner_cell = mi.only(corner)

                if not corner_cell.bival or corner_cell != bival:
                    continue

                if (
                    len({bival.row, bv_c1.row, bv_c2.row, corner_cell.row}) != 2
                    or len({bival.col, bv_c1.col, bv_c2.col, corner_cell.col}) != 2
                    or len({bival.house, bv_c1.house, bv_c2.house, corner_cell.house}) != 2
                    and any([bv_c2.shares_row(corner_cell), bv_c2.shares_col(corner_cell)])
                ):
                    continue

                if len({c for c in bival_sl if i in c}) != 3:
                    continue

                if bival.equals(corner_cell):
                    continue

                if len(b1_c + [corner_cell, bival]) != 4:
                    continue

                for cell in [bival, corner_cell]:
                    cell: Cell
                    v1, v2 = cell.can
                    sl = [c for c in cell.sightline.open if v1 in c.can and c not in [bv_c1, bv_c2, bival, corner_cell]]
                    if sl and len(sl) > 3:
                        set_log(
                            f"{v1}\n\t{c1!r}\n\t{c2!r}\n\t{bv_c2!r}\n\t{corner_cell!r}", fn="hidden_rectangle_type_4"
                        )
                        yield Excluded([cell], {v1})
                    sl = [c for c in cell.sightline.open if v2 in c.can and c not in [bv_c1, bv_c2, bival, corner_cell]]
                    if sl and len(sl) > 3:
                        set_log(
                            f"{v2}\n\t{c1!r}\n\t{c2!r}\n\t{bv_c2!r}\n\t{corner_cell!r}", fn="hidden_rectangle_type_4"
                        )
                        yield Excluded([cell], {v2})

                yield NoOp()
            yield NoOp()
