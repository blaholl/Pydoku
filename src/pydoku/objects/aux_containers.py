"""Module containing auxiliary container types."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .cell import Cell


@dataclass
class StrongLink:
    """Hashable dataclass representing two :class:`Cell` objects sharing a strong link.

    Attributes:
        link (int): Candidate number linking the two cells.
        cell_1 (Cell): :class:`Cell` 1.
        cell_2 (Cell): :class:`Cell` 2.
        row (bool): :const:`True` if both cells share a :class:`Row`.
        col (bool): :const:`True` if both cells share a :class:`Column`.
        house (bool): :const:`True` if both cells share a :class:`House`.
        diagonal (bool): :const:`True` if both cells share a :class:`House` but neither a :class:`Row` nor :class:`Column`.
    """

    link: int
    cell_1: Cell
    cell_2: Cell

    def __post_init__(self) -> None:
        self.row = self.cell_1.row == self.cell_2.row
        self.col = self.cell_1.col == self.cell_2.col
        self.house = self.cell_1.house == self.cell_2.house
        self.diagonal = all([self.house is True, self.row is False, self.col is False])

    def __eq__(self, other: StrongLink) -> bool:
        return all(
            [
                self.cell_1 == other.cell_1,
                self.cell_2 == other.cell_2,
                self.link == other.link,
            ]
        )

    def __hash__(self) -> int:
        return hash((self.link, self.cell_1, self.cell_2))

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(Link={self.link}, c1=({self.cell_1.idx}, [{self.cell_1.pos}]), c2=({self.cell_2.idx}, [{self.cell_2.pos}]))"

    def get_cells(self) -> tuple[Cell, Cell]:
        """Convenience function for returning :attr:`cell_1` and :attr:`cell_2`.

        Returns:
            tuple[Cell, Cell]: :type:`tuple` containing :attr:`cell_1` and :attr:`cell_2`.
        """
        return self.cell_1, self.cell_2


@dataclass
class ConjugatePair:
    link: int
    cell_1: Cell
    cell_2: Cell

    row: bool | None = None
    col: bool | None = None
    house: bool | None = None
    diagonal: bool | None = None

    def __post_init__(self) -> None:
        self.row = self.cell_1.row == self.cell_2.row
        self.col = self.cell_1.col == self.cell_2.col
        self.house = self.cell_1.house == self.cell_2.house
        self.diagonal = all([self.house is True, self.row is False, self.col is False])

    def __eq__(self, other: ConjugatePair) -> bool:
        return all(
            [
                self.cell_1 == other.cell_1,
                self.cell_2 == other.cell_2,
                self.link == other.link,
            ]
        )

    def __hash__(self) -> int:
        return hash((self.link, self.cell_1, self.cell_2))

    def get_cells(self) -> tuple[Cell, Cell]:
        return self.cell_1, self.cell_2
