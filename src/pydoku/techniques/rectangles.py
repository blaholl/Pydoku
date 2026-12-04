import itertools as it
from collections.abc import Generator
from functools import cache
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import Chute, Rank
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


@cache
class AvoidableRectangle(Technique):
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
            c1_solved: list[Cell] = []
            c2_solved: list[Cell] = []
            for col in c1:
                c1_solved.extend(c for c in col if c.solved and not c.initial)
            for col in c2:
                c2_solved.extend(c for c in col if c.solved and not c.initial)

            if isinstance(c1, Rank):
                self.ranks = True

            c1_pairs = list(
                mi.filter_map(
                    lambda x: x if Policy.is_solved_pair(*x, self.ranks) else None,
                    it.product(c1_solved, repeat=2),
                )
            )
            c2_pairs = list(
                mi.filter_map(
                    lambda x: x if Policy.is_solved_pair(*x, self.ranks) else None,
                    it.product(c2_solved, repeat=2),
                )
            )

            for p1, p2 in it.chain.from_iterable([c1_pairs, c2_pairs]):
                r: int = 0
                target: list[Cell] = []
                if self.ranks:
                    sl1 = [c for c in p1.sightline.col if all([c.solved, p2.solution == c.solution, not c.initial])]
                    if sl1 and len(sl1) == 1:
                        t = sl1[0]
                        r = t.idx - p1.idx
                        if r:
                            target = [c for c in p2.sightline.col.open if c.idx == p2.idx + r and p1.solution in c]

                    sl2 = [c for c in p2.sightline.col if all([c.solved, p1.solution == c.solution, not c.initial])]
                    if sl2 and len(sl2) == 1:
                        t = sl2[0]
                        r = t.idx - p2.idx
                        if r:
                            target = [c for c in p1.sightline.col.open if c.idx == p1.idx + r and p2.solution in c]
                    if r == 0 or len(target) != 1:
                        continue
                else:
                    sl1 = [c for c in p1.sightline.row if all([c.solved, p2.solution == c.solution, not c.initial])]
                    if sl1 and len(sl1) == 1:
                        t = sl1[0]
                        r = t.idx - p1.idx
                        if r:
                            target = [c for c in p2.sightline.row.open if c.idx == p2.idx + r and p1.solution in c]

                    sl2 = [c for c in p2.sightline.row if all([c.solved, p1.solution == c.solution, not c.initial])]
                    if sl2 and len(sl2) == 1:
                        t = sl2[0]
                        r = t.idx - p2.idx
                        if r:
                            target = [c for c in p1.sightline.row.open if c.idx == p1.idx + r and p2.solution in c]
                    if r == 0 or len(target) != 1:
                        continue

                yield Excluded(target, [p1.solution, p2.solution])

            yield NoOp()
