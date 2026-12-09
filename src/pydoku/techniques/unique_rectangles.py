import itertools as it
from collections.abc import Generator, Iterable
from functools import cache
from typing import TYPE_CHECKING

import more_itertools as mi

from ..objects.containers import Chute, Column, Orient, Rank, Row
from ..utils import set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result, Solved
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


@cache
class UniqueRectangle(Technique):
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
                # if solution := self.type_2(p1, p2):
                #     yield solution
                #     continue
                # if solution := self.type_3(p1, p2):
                #     yield solution
                #     continue
                # if solution := self.type_4(p1, p2):
                #     yield solution
                #     continue
                # if solution := self.type_5(p1, p2):
                #     yield solution
                #     continue

            yield NoOp()

        yield NoOp()

    def type_1(self, p1: Cell, p2: Cell) -> Result:
        t: Cell = None
        super: Cell = None
        orient: str = Orient.COLUMN if self.ranks else Orient.ROW

        if m1 := [c for c in self.get_sl(p1, orient, True) if c == p1 and c == p2 and not (c.shares_house(p1))]:
            t: Cell = mi.only(m1)
        if m2 := [c for c in self.get_sl(p2, orient, True) if c == p2 and c == p1 and not (c.shares_house(p2))]:
            t: Cell = mi.only(m2)

        if not t:
            return NoOp()

        if s := [c for c in self.get_sl(t, self.flip(orient), True) if set(c.can) > set(t.can) and c.shares_house(t)]:
            super: Cell = mi.only(s) if len(s) == 1 else super

        if not super:
            return NoOp()

        if (
            len({p1.row, p2.row, super.row, t.row}) != 2
            or len({p1.col, p2.col, super.col, t.col}) != 2
            or len({p1.house, p2.house, super.house, t.house}) != 2
            and not (super.shares_row(t) or super.shares_col(t))
        ):
            return NoOp()

        to_keep: set[int] = set(super.can).difference(set(p1.can), set(p2.can), set(t.can))

        if not to_keep:
            return NoOp()

        set_log(f"{p1!r}\n{p2!r}\n{super!r}\n{t!r}", fn="unique_rectangle_type_1")
        if len(to_keep) == 1:
            super.solve(next(iter(to_keep)))
            yield Solved(super)
        else:
            yield Excluded(cells=[super], to_exclude=p1.can)

    def type_2(self, p1: Cell, p2: Cell) -> Result:
        return NoOp()

    def type_3(self, p1: Cell, p2: Cell) -> Result:
        return NoOp()

    def type_4(self, p1: Cell, p2: Cell) -> Result:
        return NoOp()

    def type_5(self, p1: Cell, p2: Cell) -> Result:
        return NoOp()

    def get_sl(self, cell: Cell, orientation: Orient, open_cells: bool = False) -> list[Cell]:
        """Retrieves the partial :type:`Sightline` of a :type:`Cell` based on the orientation.

        Args:
            cell (Cell): :type:`Cell` for which to retrieve the partial :type:`Sightline`.
            orientation (Orient): _description_
            open_cells (bool, optional): _description_. Defaults to False.

        Returns:
            list[Cell]: Cells in the specified :type:`Container`.
        """
        match orientation:
            case Orient.ROW:
                sl: Row = cell.sightline.row
            case Orient.COLUMN:
                sl: Column = cell.sightline.col

        return sl.open if open_cells else sl

    def flip(self, orientation: Orient) -> str:
        if orientation == Orient.ROW:
            return Orient.COLUMN
        return Orient.ROW
