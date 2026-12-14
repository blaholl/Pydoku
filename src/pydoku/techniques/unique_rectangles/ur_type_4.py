import itertools as it
from collections.abc import Generator, Iterable
from functools import cache

import more_itertools as mi

from ...objects.cell import Cell
from ...objects.containers import Column, Orient, Row
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique
from .utils import get_orientation, get_sl


@cache
class UniqueRectangleType4(Technique):
    def __init__(self, containers: list[Row | Column]) -> None:
        super().__init__(containers)
        self.containers: list[Row | Column] = containers
        self.ranks: bool = False

    def __call__(self) -> Generator[Result]:
        for container in self.containers:
            self.ranks = isinstance(container, Row)

            bivals: Iterable[Cell] = [c for c in container if c.bival]

            if not bivals or len(bivals) < 2 or mi.all_unique(bivals, key=lambda x: x.can):
                continue

            if len(bivals) > 2:
                for bv1, bv2 in it.combinations(bivals, r=2):
                    if bv1 != bv2:
                        continue
                    yield self.type_4(bv1, bv2)

            yield self.type_4(bivals[0], bivals[1])

        yield NoOp()

    def type_4(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        t1, t2 = None, None
        orient: Orient = get_orientation(p1, p2)

        if m1 := [c for c in get_sl(p1, orient.flip(), True) if set(c.can) > set(p1.can) and set(c.can) > set(p2.can)]:
            t1: Cell = mi.only(m1) if len(m1) == 1 else m1
        if m2 := [c for c in get_sl(p2, orient.flip(), True) if set(c.can) > set(p2.can) and set(c.can) > set(p1.can)]:
            t2: Cell = mi.only(m2) if len(m2) == 1 else m2

        if not (t1 and t2):
            return NoOp()

        if any([isinstance(t1, list), isinstance(t2, list)]):
            return NoOp()

        t1_sightline: Row | Column = None
        if t1.shares_col(t2):
            t1_sightline = t1.sightline.col
        elif t1.shares_row(t2):
            t1_sightline = t1.sightline.row

        counts: list[int] = []
        if t1_sightline:
            counts = [k for k, v in t1_sightline.get_counts().items() if k in mi.flatten([p1.can, p2.can]) and v > 2]
            if sorted(counts) == p1.can:
                return NoOp()

        if not counts:
            return NoOp()

        if sorted(counts) == sorted(p1.can) or sorted(counts) == sorted(p2.can):
            return NoOp()

        return Excluded([t1, t2], counts)
