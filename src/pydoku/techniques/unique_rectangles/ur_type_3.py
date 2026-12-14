import itertools as it
from collections.abc import Generator, Iterable
from functools import cache

import more_itertools as mi

from ...objects.cell import Cell
from ...objects.containers import Chute, Orient, Rank
from ...utils.policies import Policy
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique
from .utils import get_orientation, get_sl


class UniqueRectangleType3(Technique):
    """Callable class to check for Unique Rectangle Type 3."""

    def __init__(self, chutes: tuple[Chute]) -> None:
        super().__init__(chutes)
        self.chutes: tuple[Chute] = chutes
        self.ranks: bool = False

    def __call__(self) -> Generator[Result]:
        c1: Chute
        c2: Chute

        for c1, c2 in self.chutes:
            if c1 == c2:
                continue

            self.ranks = isinstance(c1, Rank)

            c1_bivals: Iterable[Cell] = it.chain.from_iterable((c for c in con if c.bival) for con in c1)
            c2_bivals: Iterable[Cell] = it.chain.from_iterable((c for c in con if c.bival) for con in c2)

            pairs: Iterable[tuple[Cell]] = (
                mi.filter_map(
                    lambda x: x if Policy.is_double(*x, self.ranks) else None,
                    it.product(s, repeat=2),
                )
                for s in (c1_bivals, c2_bivals)
            )

            if not pairs:
                continue

            for p1, p2 in it.chain.from_iterable(pairs):
                p1: Cell
                p2: Cell
                if p1.idx == p2.idx or p1 != p2:
                    continue

                yield from self.type_3(p1, p2)

            yield NoOp()

        yield NoOp()

    def type_3(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        t1, t2 = None, None
        orient: Orient = get_orientation(p1, p2)

        if m1 := [
            c
            for c in get_sl(p1, orient.flip(), True)
            if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and not (c.shares_house(p1))
        ]:
            t1: Cell = mi.only(m1) if len(m1) == 1 else m1
        if m2 := [
            c
            for c in get_sl(p2, orient.flip(), True)
            if (set(c.can) > set(p2.can) and set(c.can) > set(p1.can)) and not (c.shares_house(p2))
        ]:
            t2: Cell = mi.only(m2) if len(m2) == 1 else m2

        print(t1, t2)

        if isinstance(t1, list) and isinstance(t2, list):
            return NoOp()

        if isinstance(t1, list) and isinstance(t2, Cell):
            t1 = {c for c in t1 if c == t2}
            if len(t1) == 1:
                t1 = next(iter(t1))

        if isinstance(t2, list) and isinstance(t1, Cell):
            t2 = {c for c in t2 if c == t1}
            if len(t2) == 1:
                t2 = next(iter(t2))

        if not (t1 and t2):
            return NoOp()

        if not t1.shares_house(t2):
            return NoOp()

        print(t1, t2)

        diff = (set(t1.can) | set(t2.can)) - (set(p1.can) & set(p2.can))

        if any(p for p in diff if p in [p1.can, p2.can]):
            return NoOp()

        target_group = [p1, p2, t1, t2]

        if len(target_group) != 4:
            return NoOp()

        orientation: Orient = get_orientation(t1, t2)
        if not orientation:
            return NoOp()

        if orientation == Orient.ROW:
            t1_sl = [c for c in t1.sightline.row.open + t1.sightline.house.open if c not in target_group]
            t2_sl = [c for c in t2.sightline.row.open + t1.sightline.house.open if c not in target_group]
        else:
            t1_sl = [c for c in t1.sightline.col.open + t1.sightline.house.open if c not in target_group]
            t2_sl = [c for c in t1.sightline.col.open + t1.sightline.house.open if c not in target_group]

        t_sl = set(t1_sl) & set(t2_sl)

        print(diff)

        # target: list[Cell] = []
        # if len(diff) == 1:
        target: list[Cell] = [
            c for c in t_sl if c not in target_group and (set(c.can) <= diff or c.can == sorted(diff))
        ]

        if not target:
            cells = [c for c in t_sl if any(num in diff for num in c.can)]

            print(cells)

        if not target:
            return NoOp()

        filtered_sl = [c for c in t_sl if c not in target_group + target]

        print(filtered_sl)

        if not filtered_sl:
            return NoOp()

        yield Excluded(filtered_sl, diff)
