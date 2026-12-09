import logging
from collections.abc import Iterable
from dataclasses import dataclass
from functools import singledispatchmethod
from typing import TYPE_CHECKING

from ..utils import EmptyCellError, IllegalAnswerError, set_log

if TYPE_CHECKING:
    from .aux_containers import ConjugatePair, StrongLink
    from .containers import Sightline


@dataclass
class Loc:
    r: int
    c: int
    h: int

    def __eq__(self, other: tuple[int]) -> bool:
        return (self.r, self.c, self.h) == other

    def __str__(self) -> str:
        return f"r={self.r}, c={self.c}, h={self.h}"


class Cell:
    """Class representing individual cells.

    Attributes:
        idx (int): :type:`Cell` number assigned iteratively by row. Correspionds to :attr:`board.index` key.
        pos (Loc): :type:`Loc` object containing :type:`Row`, :type:`Column`, :type:`House` indexes.
        row (int): :type:`Row` index.
        col (int): :type:`Column` index.
        house (int): :type:`House` index.
        initial (bool): :const:`True` if the cell is initialized with a solution, else :const:`False`.
        solved (bool): Whether the :type:`Cell` is solved.
        solution (int | None): Set when the :type:`Cell` is solved. Otherwise :const:`None`.
        sightline (Sightline): All cells in the :type:`Row`, :type:`Column`, :type:`House` containers able to be seen \
            by the given :type:`Cell`.
        strong_links (set[StrongLink]): Set of :type:`StrongLink` objects representing cells with candidates strongly \
            linked to the given :type:`Cell`.
        conjugate_pairs (set[ConjugatePair]): Set of :type:`ConjugatePair` objects representing conjugate pairs \
            with the given :type:`Cell`.
    """

    def __init__(
        self,
        idx: int,
        coords: tuple[int],
        solved: bool = False,
        solution: int | None = None,
    ) -> None:
        """Initialize the :type:`Cell` class.

        Args:
            idx (int): :type:`Cell` number assigned iteratively by row. Correspionds to :attr:`board.index` key.
            coords (tuple[int]): :type:`Tuple` containing :type:`Row`, :type:`Column`, :type:`House` indexes. \
                Packaged as a :type:`Loc` object.
            solved (bool): Whether the :type:`Cell` is solved.
            solution (int | None): Set when the :type:`Cell` is solved. Otherwise :const:`None`.
        """
        self.idx: int = idx
        self.pos: Loc = Loc(*coords)
        self.row: int = self.pos.r
        self.col: int = self.pos.c
        self.house: int = self.pos.h

        self.initial: bool = False

        self.solved: bool = solved
        self.solution: int | None = solution

        self._exc: set[int] = set()
        self._can: set[int] = set()
        self._bival: bool = len(self._can) == 2

        self.sightline: Sightline = None
        self.strong_links: set[StrongLink] = set()
        self.conjugate_pairs: set[ConjugatePair] = set()

    @property
    def exc(self) -> list[int]:
        """Candidates excluded from an unsolved :type:`Cell`. Emptied when :attr:`solved` is :const:`True`.

        Returns:
            list[int]: A sorted :type:`list` of known exclusions.
        """
        if not self.solved:
            return sorted(self._exc)
        return []

    @exc.setter
    def exc(self, other: int | set[int]) -> None:
        """Sets exclusions. Accepts either a single :type:`int` or :type:`set[int]`.

        Args:
            other (int | set[int]): :type:`int` or :type:`set[int]`.
        """
        if not self.solved:
            if isinstance(other, int):
                self._exc = self._exc.add(other)
            elif isinstance(other, set):
                self._exc |= other

    @property
    def can(self) -> list[int]:
        """Possible candidates for an unsolved :type:`Cell`. Emptied when :attr:`solved` is :const:`True`.

        Returns:
            list[int]: A sorted :type:`list` of potential candidates.
        """
        if not self.solved:
            return sorted(self._can)
        return []

    @can.setter
    def can(self, other: int | set[int]) -> None:
        """_summary_

        Args:
            other (int | set[int]): _description_
        """
        if not self.solved:
            if isinstance(other, int):
                self._can = self._can.add(other)
            elif isinstance(other, set):
                self._can |= other

    @property
    def bival(self) -> bool:
        """Checks if a :type:`Cell` is a bivalue cell.

        Returns:
            bool: :const:`True` if only two candidates exist in :attr:`can`.
        """
        return len(self._can) == 2

    def __repr__(self) -> str:
        """Repr dunder method method. Displays attributes based on state.

        Returns:
            str: Repr string.
        """
        base: str = f"{self.__class__.__name__}(idx={self.idx}, (r={self.pos.r}, c={self.pos.c}, h={self.pos.h}), can={self.can}, exc={self.exc}"
        if self.initial:
            return f"{base}, solved={self.solved}, solution={self.solution}, initial={self.initial})"
        elif self.solved:
            return f"{base}, solved={self.solved}, solution={self.solution})"
        elif self.bival:
            return f"{base}, bival={self.bival})"
        else:
            return f"{base})"

    def __str__(self) -> str:
        """String output of the :type:`Cell`.

        Returns:
            str: :type:`str` representation of :attr:`solution` if :attr:`solved`, else the :attr:`can`/:attr:`exc` lists.
        """
        if self.solved:
            return str(self.solution)
        return f"[{','.join(str(c) for c in self.can)}] / [{','.join(str(e) for e in self.exc)}]"

    def __hash__(self) -> int:
        """_summary_

        Returns:
            int: _description_
        """
        return hash((self.idx, self.solved, self.solution))

    def __eq__(self, other: Cell | int) -> bool:
        """Compares the :attr:`can` attribute of one :type:`Cell` to another.

        Args:
            other (Cell | int): The :type:`Cell` to which to compare if not :attr:`self.solved`. If
                :attr:`self.solved`, compares :attr:`self.solution` to an :type:`int`.

        Returns:
            bool: :const:`True` if equal, else :const:`False`.
        """
        if self.solved and isinstance(other, int):
            return self.solution == other

        return self.can == other.can

    def __contains__(self, i: int) -> bool:
        """_summary_

        Args:
            i (int): _description_

        Returns:
            bool: _description_
        """
        return i in self.can

    def __len__(self) -> int:
        """Length of the cell's :attr:`can` list.

        Returns:
            int: Length of the cell's :attr:`can` list.
        """
        return len(self.can)

    @singledispatchmethod
    def pop(self, can: int) -> None:
        """_summary_

        Args:
            can (int | Iterable[int]): _description_

        Raises:
            EmptyCellError: _description_
        """
        if not self._can:
            set_log(
                msg=f"EmptyCellError: Cell {self.pos!r} is empty",
                level=logging.CRITICAL,
                fn="pop",
            )
            raise EmptyCellError(f"Cell {self.pos!r} is empty")

        if can in self._can:
            self._can.remove(can)
            self._exc.add(can)

    @pop.register(Iterable)
    def _(self, can: Iterable[int]) -> None:
        """_summary_

        Args:
            can (Iterable[int]): _description_

        Raises:
            EmptyCellError: _description_
        """
        for c in can:
            if not self._can:
                set_log(
                    msg=f"EmptyCellError: Cell {self.pos!r} is empty",
                    level=logging.CRITICAL,
                    fn="pop",
                )
                raise EmptyCellError(f"Cell {self.pos!r} is empty")

            if c in self._can:
                self._can.remove(c)
                self._exc.add(c)

    def solve(self, answer: int | None) -> None:
        """Sets :attr:`self.solution` and :attr:`self.solved` if the passed ``answer`` argument is not in :attr:`self.exc`.

        Otherwise, raises :exc:`IllegalAnswerError`.

        Zeroes out :attr:`self.exc` and :attr:`self.can`.

        Args:
            answer (int): :type:`int` representing the solution to the :class:`Cell`.

        Raises:
            IllegalAnswerError: Raises when ``answer`` is found in :attr:`self.exc`.
        """
        if answer == 0:
            pass
        elif answer not in self._exc:
            self.solution = answer
            self.solved = True
            self._can = set()
            self._exc = set()
        else:
            set_log(
                msg=f"IllegalAnswerError: {answer} is in Cell({self.pos!s})'s exclusion list",
                level=logging.CRITICAL,
                fn="solve",
            )
            raise IllegalAnswerError(f"{answer} is in Cell({self.pos!s})'s exclusion list")

    def sees(self, other: Cell) -> bool:
        return any([self.row == other.row, self.col == other.col, self.house == other.house])

    def equals(self, other: Cell) -> bool:
        return (self.idx, self.row, self.col, self.house) == (
            other.idx,
            other.row,
            other.col,
            other.house,
        )

    def shares_row(self, other: Cell) -> bool:
        return self.row == other.row

    def shares_col(self, other: Cell) -> bool:
        return self.col == other.col

    def shares_house(self, other: Cell) -> bool:
        return self.house == other.house
