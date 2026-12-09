import itertools as it
from collections.abc import Generator, Iterable
from functools import cache
from typing import TYPE_CHECKING

import more_itertools as mi

from ...objects.containers import Chute, Orient, Rank, Row
from ...utils import set_log
from ...utils.policies import Policy
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique

if TYPE_CHECKING:
    from ...objects import Cell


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
                c2: Iterable[Cell] = it.chain.from_iterable((c for c in con.open) for con in c2)

                if not (c1_bivals or c2):
                    continue

            print(list(c1_bivals), list(c2))

            pairs: Iterable[tuple[Cell]] = (
                mi.filter_map(
                    lambda x: x if Policy.is_double(*x, self.ranks) else None,
                    it.product(s, repeat=2),
                )
                for s in (c1_bivals, c2)
            )

            if not pairs:
                continue

            for p1, p2 in it.chain.from_iterable(pairs):
                p1: Cell
                p2: Cell
                if p1.idx == p2.idx:
                    continue

                yield from self.type_2(p1, p2)

            yield NoOp()

    def type_2(self, p1: Cell, p2: Cell) -> Result:
        print(p1, p2)
        yield NoOp()
