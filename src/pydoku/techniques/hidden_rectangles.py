# import itertools as it
from collections.abc import Generator, Iterable
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import House
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result, Solved
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


class HiddenRectangleType1(Technique):
    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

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
            if c1.shares_col(c2):
                sl1: list[Cell] = [c for c in c1.sightline.row.open if all(i in c for i in c1.can) and c not in cells]
                sl2: list[Cell] = [c for c in c2.sightline.row.open if all(i in c for i in c2.can) and c not in cells]
            else:
                sl1: list[Cell] = [c for c in c1.sightline.col.open if all(i in c for i in c1.can) and c not in cells]
                sl2: list[Cell] = [c for c in c2.sightline.col.open if all(i in c for i in c2.can) and c not in cells]

            if not (len(sl1) == 1 and len(sl2) == 1):
                continue

            cells2: list[Cell] = sl1 + sl2

            if not cells2[0].shares_house(cells2[1]):
                continue

            house_2_idx: int = cells2[0].house
            house_2 = mi.only(h for h in self.houses if h.idx == house_2_idx)

            if not house_2 or house_2 is None:
                continue

            house_2_counts = {k: v for k, v in house_2.get_counts().items() if k in candidates if v != 2}

            yield Excluded(cells2, house_2_counts.keys())

        yield NoOp()


class HiddenRectangleType2(Technique):
    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

    def __call__(self) -> Generator[Excluded, None, NoOp]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if not counts:
                return NoOp()

            for i in counts:
                candidates: list[Cell] = [c for c in house if i in c]
                if len(candidates) != 2:
                    continue

                c1, c2 = candidates[0], candidates[1]
                if c1.shares_row(c2):
                    sl1 = [c for c in c1.sightline.col.open if i in c and c not in candidates]
                    sl2 = [c for c in c2.sightline.col.open if i in c and c not in candidates]
                elif c1.shares_col(c2):
                    sl1 = [c for c in c1.sightline.row.open if i in c not in candidates]
                    sl2 = [c for c in c2.sightline.row.open if i in c not in candidates]
                else:
                    continue

                if not (len(sl1) == 1 and len(sl2) == 1):
                    continue

                sl_1, sl_2 = mi.only(sl1), mi.only(sl2)

                if not sl_1.shares_house(sl_2):
                    continue

                all_cells: list[Cell] = [c1, c2, sl_1, sl_2]

                intersects = set(c1.can).intersection(set(c2.can), set(sl_1.can), set(sl_2.can))
                if len(intersects) != 2:
                    continue

                for cell in all_cells:
                    if len(cell) == 2:
                        target, diff = cell, set(cell.can) - {i}

                all_sl: set[Cell] = {c for c in target.sightline.row.open + target.sightline.col.open if c in all_cells}

                t_cell = set(all_cells) - all_sl

                if len(t_cell) != 1:
                    continue

                yield Excluded(t_cell, diff)

            yield NoOp()


class HiddenRectangleType3(Technique):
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

                for bvc in bvcs:
                    bvc.solve(i)
                    yield Solved(bvc)

            yield NoOp()


class HiddenRectangleType4(Technique):
    def __init__(self, houses: Iterable[House]) -> None:
        super().__init__(houses)
        self.houses: Iterable[House] = list(houses)

    def __call__(self) -> Generator[Excluded, None, NoOp]:
        for house in self.houses:
            candidates: list[int] = []
            counts = {k: v for k, v in house.get_counts().items() if v == 2}
            if not counts:
                return NoOp()

            for i in counts:
                candidates: list[Cell] = [c for c in house if i in c]
                if len(candidates) != 2:
                    continue

                c1, c2 = candidates[0], candidates[1]
                if c1.shares_row(c2):
                    sl1 = [c for c in c1.sightline.col.open if i in c]
                    sl2 = [c for c in c2.sightline.col.open if i in c]
                elif c1.shares_col(c2):
                    sl1 = [c for c in c1.sightline.row.open if i in c]
                    sl2 = [c for c in c2.sightline.row.open if i in c]
                else:
                    continue

                if not (len(sl1) == 1 and len(sl2) == 1):
                    return NoOp()

                print(sl1, sl2)
        yield NoOp()
