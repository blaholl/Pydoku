import itertools as it
from collections.abc import Generator, Iterable
from functools import cache

import more_itertools as mi

from ...objects.cell import Cell
from ...objects.containers import Chute, Orient, Rank
from ...utils import set_log
from ...utils.policies import Policy
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique
from .utils import get_sl


@cache
class UniqueRectangleType2(Technique):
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
            c1_bivals: Iterable[Cell] = it.chain.from_iterable((c for c in con.open if c.bival) for con in c1)
            if c1_bivals:
                c2_cells: Iterable[Cell] = it.chain.from_iterable((c for c in con.open if c.bival) for con in c2)

                if not (c1_bivals or c2_cells):
                    continue

            pairs: Iterable[tuple[Cell]] = (
                mi.filter_map(
                    lambda x: x if Policy.is_double(*x, self.ranks) else None,
                    it.product(s, repeat=2),
                )
                for s in (c1_bivals, c2_cells)
            )

            if not pairs:
                continue

            for p1, p2 in it.chain.from_iterable(pairs):
                p1: Cell
                p2: Cell
                if p1.idx == p2.idx or not p1.shares_house(p2):
                    continue

                yield from self.type_2(p1, p2)

            yield NoOp()

    def type_2(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        t1, t2 = None, None
        orient: str = Orient.COLUMN if self.ranks else Orient.ROW

        if m1 := [
            c
            for c in get_sl(p1, orient, True)
            if (set(c.can) > set(p1.can) and set(c.can) > set(p2.can)) and not (c.shares_house(p1))
        ]:
            t1: Cell = mi.only(m1) if len(m1) == 1 else m1
        if m2 := [
            c
            for c in get_sl(p2, orient, True)
            if (set(c.can) > set(p2.can) and set(c.can) > set(p1.can)) and not (c.shares_house(p2))
        ]:
            t2: Cell = mi.only(m2) if len(m2) == 1 else m2

        if isinstance(t1, list) and isinstance(t2, list):
            return NoOp()

        if isinstance(t1, list) and isinstance(t2, Cell):
            t1 = {c for c in t1 if c == t2}
            if len(t1) == 1:
                t1: Cell = next(iter(t1))

        if isinstance(t2, list) and isinstance(t1, Cell):
            t2 = {c for c in t2 if c == t1}
            if len(t2) == 1:
                t2: Cell = next(iter(t2))

        if not (t1 and t2):
            return NoOp()

        if not t1.shares_house(t2):
            return NoOp()

        diff = (set(t1.can) - set(p1.can)) | (set(t2.can) - set(p2.can))

        if len(diff) != 1:
            return NoOp()

        if any(p for p in diff if p in [p1.can, p2.can]):
            return NoOp()

        target_group: list[Cell] = [p1, p2, t1, t2]

        # print([len(c) == 2 for c in target_group])

        if sum([len(c) == 2 for c in target_group]) not in [1, 2]:
            return NoOp()

        t_sl = {
            c for c in t1.sightline.open if next(iter(diff)) in c and set(c.can) > diff and c not in target_group
        } & {c for c in t2.sightline.open if next(iter(diff)) in c and set(c.can) > diff and c not in target_group}

        if not t_sl:
            return NoOp()

        if len(t_sl) < len(diff):
            return NoOp()

        set_log(
            msg=f"{', '.join(str(i) for i in diff)}\n\t{'\n\t'.join(repr(c) for c in target_group)}",
            fn="unique_rectangle_type_2",
        )
        yield Excluded(t_sl, diff)
