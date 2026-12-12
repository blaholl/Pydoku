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


@cache
class UniqueRectangleType4(Technique):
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

                yield from self.type_4(p1, p2)

            yield NoOp()

        yield NoOp()

    def type_4(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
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

        yield NoOp()
