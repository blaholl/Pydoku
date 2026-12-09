import itertools as it
from collections.abc import Generator, Iterable
from functools import lru_cache
from typing import TYPE_CHECKING, override

import more_itertools as mi

from ..objects.containers import Chute, Column, Rank, Row
from ..utils import set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell


@lru_cache
class AvoidableRectangle(Technique):
    @override
    def __init__(self, chutes: tuple[Chute]) -> None:
        super().__init__(chutes)
        self.chutes: tuple[Chute] = chutes
        self.ranks: bool = False

    @override
    def __call__(self) -> Generator[Result]:
        c1: Chute
        c2: Chute

        for c1, c2 in self.chutes:
            if c1 == c2:
                continue

            self.ranks = isinstance(c1, Rank)

            c1_solved: Iterable[Cell] = it.chain.from_iterable(
                (c for c in con if c.solved and not c.initial) for con in c1
            )
            c2_solved: Iterable[Cell] = it.chain.from_iterable(
                (c for c in con if c.solved and not c.initial) for con in c2
            )

            pairs: Iterable[tuple[Cell]] = (
                mi.filter_map(
                    lambda x: x if Policy.is_solved_pair(*x, self.ranks) else None,
                    it.product(s, repeat=2),
                )
                for s in (c1_solved, c2_solved)
            )

            for p1, p2 in it.chain.from_iterable(pairs):
                yield from self.set_av(p1, p2)
                yield from self.set_av(p2, p1)

    def set_av(self, p1: Cell, p2: Cell) -> Generator[Excluded, None, NoOp]:
        """_summary_

        Args:
            p1 (Cell): _description_
            p2 (Cell): _description_

        Returns:
            _type_: _description_

        Yields:
            Generator[Excluded, None, NoOp]: _description_
        """
        r: int = 0
        orient: str = "col" if self.ranks else "row"

        if sl := [c for c in self.get_sl(p1, orient) if all([c.solved, p2.solution == c.solution, not c.initial])]:
            if len(sl) != 1:
                return NoOp()

            r = mi.only(sl).idx - p1.idx

        if r == 0:
            return NoOp()

        target: list[Cell] = [c for c in self.get_sl(p2, orient, True) if c.idx == p2.idx + r and p1.solution in c]

        if len(target) != 1:
            return NoOp()

        set_log(f"{target!r}\n{p1!r}\n{p2!r}", fn="avoidable_rectangle")

        yield Excluded(target, [p1.solution, p2.solution])

    def get_sl(self, cell: Cell, orientation: str, open_cells: bool = False) -> list[Cell]:
        """_summary_

        Args:
            cell (Cell): _description_
            orientation (str): _description_
            open_cells (bool, optional): _description_. Defaults to False.

        Returns:
            list[Cell]: _description_
        """
        match orientation:
            case "row":
                sl: Row = cell.sightline.row
            case "col":
                sl: Column = cell.sightline.col

        return sl.open if open_cells else sl
