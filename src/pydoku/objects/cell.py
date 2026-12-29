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
        idx (int): :class:`Cell` number assigned iteratively by row. Correspionds to :attr:`board.index` key.
        pos (Loc): :class:`Loc` object containing :class:`Row`, :class:`Column`, :class:`House` indexes.
        row (int): :class:`Row` index.
        col (int): :class:`Column` index.
        house (int): :class:`House` index.
        initial (bool): :const:`True` if the cell is initialized with a solution, else :const:`False`.
        solved (bool): Whether the :class:`Cell` is solved.
        solution (int | None): Set when the :class:`Cell` is solved. Otherwise :const:`None`.
        sightline (Sightline): All cells in the :class:`Row`, :class:`Column`, :class:`House` containers able to be seen
            by the given :class:`Cell`.
        strong_links (set[StrongLink]): Set of :class:`StrongLink` objects representing cells with candidates strongly
            linked to the given :class:`Cell`.
        conjugate_pairs (set[ConjugatePair]): Set of :class:`ConjugatePair` objects representing conjugate pairs
            with the given :class:`Cell`.
    """

    def __init__(
        self,
        idx: int,
        coords: tuple[int],
        solved: bool = False,
        solution: int | None = None,
    ) -> None:
        """Initialize the :class:`Cell` class.

        Args:
            idx (int): :class:`Cell` number assigned iteratively by row. Correspionds to :attr:`board.index` key.
            coords (tuple[int]): :type:`tuple` containing :class:`Row`, :class:`Column`, :class:`House` indexes.
                Packaged as a :class:`Loc` object.
            solved (bool): Whether the :class:`Cell` is solved.
            solution (int | None): Set when the :class:`Cell` is solved. Otherwise :const:`None`.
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
        """Candidates excluded from an unsolved :class:`Cell`. Emptied when :attr:`self.solved` is :const:`True`.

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
        """Possible candidates for an unsolved :class:`Cell`. Emptied when :attr:`self.solved` is :const:`True`.

        Returns:
            list[int]: A sorted :type:`list` of potential candidates.
        """
        if not self.solved:
            return sorted(self._can)
        return []

    @can.setter
    def can(self, other: int | set[int]) -> None:
        """Sets candidates. Accepts either a single :type:`int` or :type:`set[int]`.

        Args:
            other (int | set[int]): :type:`int` or :type:`set[int]`.
        """
        if not self.solved:
            if isinstance(other, int):
                self._can = self._can.add(other)
            elif isinstance(other, set):
                self._can |= other

    @property
    def bival(self) -> bool:
        """Checks if a :class:`Cell` is a bivalue cell.

        Returns:
            bool: :const:`True` if only two candidates exist in :attr:`self.can`.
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
        # elif self.strong_links:
        #     return f"{base}, bival={self.bival}, strong_links=[{', '.join(repr(sl) for sl in self.strong_links)}])"
        else:
            return f"{base})"

    def __str__(self) -> str:
        """String output of the :class:`Cell`.

        Returns:
            str: :type:`str` representation of :attr:`solution` if :attr:`solved`, else the :attr:`can`/:attr:`exc` lists.
        """
        if self.solved:
            return str(self.solution)
        return f"[{','.join(str(c) for c in self.can)}] / [{','.join(str(e) for e in self.exc)}]"

    def __hash__(self) -> int:
        """Internal hashing function for allowing :class:`Cell` objects to become :set:`set` members.

        Returns:
            int: Derived hash value.
        """
        return hash((self.idx, self.solved, self.solution))

    def __eq__(self, other: Cell | int) -> bool:
        """Compares the :attr:`can` attribute of one :class:`Cell` to another.

        Args:
            other (Cell | int): The :class:`Cell` to which to compare if not :attr:`self.solved`. If
                :attr:`self.solved`, compares :attr:`self.solution` to an :type:`int`.

        Returns:
            bool: :const:`True` if equal, else :const:`False`.
        """
        if self.solved and isinstance(other, int):
            return self.solution == other

        return self.can == other.can

    def __contains__(self, i: int) -> bool:
        """Check if :var:`i` is in :attr:`self.can`.

        Args:
            i (int): A value to check.

        Returns:
            bool: :const:`True` if the value is in the candidate list.
        """
        return i in self.can

    def __len__(self) -> int:
        """Length of the cell's :attr:`self.can` list.

        Returns:
            int: Length of the cell's :attr:`self.can` list.
        """
        return len(self.can)

    def __lt__(self, other: Cell) -> bool:  # is_subset
        return self._can < set(other.can)

    def __le__(self, other: Cell) -> bool:  # is_proper_subset
        return self._can <= set(other.can)

    def __gt__(self, other: Cell) -> bool:  # is_superset
        return self._can > set(other.can)

    def __ge__(self, other: Cell) -> bool:  # is_proper_superset
        return self._can >= set(other.can)

    @singledispatchmethod
    def pop(self, can: int) -> None:
        """Removes a candidate from the candidate list and adds it to the exclusion list.

        Accepts either a single :type:`int` or :type:`Iterable[int]`.
        Uses singledispatch to route tto the appropriate function.

        Args:
            can (int | Iterable[int]): The candidate to remove.

        Raises:
            EmptyCellError: Raised if the removal result in an empty candidate list.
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
        """Checks if one :class:`Cell` can see another.

        Args:
            other (Cell): The :class:`Cell` to check against.

        Returns:
            bool: :const:`True` if the cells can see each other.
        """
        return any([self.row == other.row, self.col == other.col, self.house == other.house])

    def equals(self, other: Cell) -> bool:
        """Checks if two :class:`Cell` objects are identical.

        Args:
            other (Cell): The :class:`Cell` to check against.

        Returns:
            bool: :const:`True` if the cells are identical.
        """
        return (self.idx, self.row, self.col, self.house) == (
            other.idx,
            other.row,
            other.col,
            other.house,
        )

    def shares_row(self, other: Cell) -> bool:
        """Checks if a :class:`Cell` shaares a :class:`Row` with another :class:`Cell`.

        Args:
            other (Cell): The :class:`Cell` to check against.

        Returns:
            bool: :const:`True` if the cells share a :class:`Row`.
        """
        return self.row == other.row

    def shares_col(self, other: Cell) -> bool:
        """Checks if a :class:`Cell` shaares a :class:`Column` with another :class:`Cell`.

        Args:
            other (Cell): The :class:`Cell` to check against.

        Returns:
            bool:  :const:`True` if the cells share a :class:`Column`.
        """
        return self.col == other.col

    def shares_house(self, other: Cell) -> bool:
        """Checks if a :class:`Cell` shaares a :class:`House` with another :class:`Cell`.

        Args:
            other (Cell): The :class:`Cell` to check against.

        Returns:
            bool:  :const:`True` if the cells share a :class:`House`.
        """
        return self.house == other.house
