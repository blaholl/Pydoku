import itertools as it
from collections.abc import Generator, Iterable
from functools import cache
from typing import TYPE_CHECKING

import more_itertools as mi

from ...objects.containers import Chute, Orient, Rank
from ...utils import set_log
from ...utils.policies import Policy
from ...utils.result import Excluded, NoOp, Result, Solved
from ..technique import Technique
from .utils import get_sl

if TYPE_CHECKING:
    from ...objects import Cell


@cache
class UniqueRectangleType1(Technique):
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
                if p1.idx == p2.idx:
                    continue

                yield from self.type_1(p1, p2)

            yield NoOp()

        yield NoOp()

    def type_1(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        t: Cell = None
        super: Cell = None
        orient: str = Orient.COLUMN if self.ranks else Orient.ROW

        if m1 := [c for c in get_sl(p1, orient, True) if c == p1 and c == p2 and not (c.shares_house(p1))]:
            t: Cell = mi.only(m1)
        if m2 := [c for c in get_sl(p2, orient, True) if c == p2 and c == p1 and not (c.shares_house(p2))]:
            t: Cell = mi.only(m2)

        if not t:
            return NoOp()

        if s := [
            c
            for c in get_sl(t, orient.flip(), True)
            if set(c.can) > set(t.can) or any(i in c.can for i in p1.can) and c.shares_house(t) and c not in [p1, p2]
        ]:
            if len(s) == 1:
                super: Cell = mi.only(s)
            else:
                filtered = [c for c in s if c.shares_col(p1) or c.shares_row(p1)]
                super = mi.only(filtered)

        if not super:
            return NoOp()

        if (
            len({p1.row, p2.row, super.row, t.row}) != 2
            or len({p1.col, p2.col, super.col, t.col}) != 2
            or len({p1.house, p2.house, super.house, t.house}) != 2
            and not (super.shares_row(t) and super.shares_col(t))
        ):
            return NoOp()

        to_keep: set[int] = set(super.can).difference(set(p1.can), set(p2.can), set(t.can))

        if not to_keep:
            return NoOp()

        set_log(
            f"{', '.join(str(i) for i in p1.can)}\n\t{p1!r}\n\t{p2!r}\n\t{super!r}\n\t{t!r}",
            fn="unique_rectangle_type_1",
        )
        if len(to_keep) == 1:
            super.solve(next(iter(to_keep)))
            yield Solved(super)
        else:
            yield Excluded(cells=[super], to_exclude=p1.can)
