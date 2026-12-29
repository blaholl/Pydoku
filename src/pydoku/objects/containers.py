import itertools as it
from collections import Counter, UserList, defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Generic, Self, override

import more_itertools as mi

from ..utils import set_log
from .aux_containers import ConjugatePair, StrongLink
from .cell import Cell

type T = Generic[T]
type C = Generic[C]
type U = Generic[U]


@dataclass
class Sightline:
    """:class:`Sightline` holds all the :class:`Cell` objects that a given :class:`Cell` can see.

    Args:
        row (Row): The :class:`Row` the :class:`Cell` belongs to.
        col (Column): The :class:`Column` the :class:`Cell` belongs to.
        house (House): The :class:`House` the :class:`Cell` belongs to.
        idx (int): The index of the :class:`Cell`.
    """

    row: Row
    col: Column
    house: House
    idx: int = None

    _open: Iterator[Cell] = field(default_factory=list)
    _solved: Iterator[Cell] = field(default_factory=list)

    @property
    def open(self) -> Iterator[Cell]:
        """Property method to return all open :class:`Cell` objects in the :class:`Sightline`.

        Returns:
            Iterator[Cell]: An :type:`Iterator` of open :class:`Cell` objects.
        """
        return mi.flatten([self.row.open, self.col.open, self.house.open])

    @property
    def solved(self) -> Iterator[Cell]:
        """Property method to return all solved :class:`Cell` objects in the :class:`Sightline`.

        Returns:
            Iterator[Cell]: An :type:`Iterator` of solved/closed :class:`Cell` objects.
        """
        return mi.flatten([self.row.closed, self.col.closed, self.house.closed])

    def propagate(self, ans: int) -> bool:
        """Remove a solution from the :class:`Cell`s within the :class:`Sightline` of a solved :class:`Cell`.

        Args:
            ans (int): The solution to a :class:`Cell` in the given :class:`Cell`'s :class:`Sightline`.

        Returns:
            bool: :const:`True` if the answer if removed from any cells.
        """
        result = False
        open = {c for c in self.open if len(c) > 1 and ans in c}
        for cell in open:
            set_log(msg=f"Removing `{ans}` from Cell({cell.pos})", fn="propagate")
            cell.pop(ans)
            # result = True
            # if len(cell) == 1:
            # cell.solve(mi.only(cell.can))
            # s = Solved(cell)
            # set_log(
            #     msg=f"Setting solution {set_result(s)}",
            #     fn="propagate",
            # )

        return result


class Orient(StrEnum):
    """Enum class to tracking the row-wise or column-wise orientation a set of :class:`Cell`s."""

    ROW = "row"
    COLUMN = "col"

    def flip(self) -> Self:
        """Helper function to flip the orientation of a :class:`Cell` set in order to get an intersecting :class:`Sightline`.

        Returns:
            str: The opposite value.
        """
        if self == self.ROW:
            return self.COLUMN
        else:
            return self.ROW


class Container[T](UserList):
    """Container object parent class representing individual :class:`Row`, :class:`Column`, and :class:`House`
        objects.

    All :class:`Container` objects are **1-indexed** in order to better align with how gameplay functions.

    Attributes:
        idx (int): Number, 1-9, of the container.
        cells (list[Cell]): :type:`list` of :class:`Cell` objects.
    """

    def __init__(self, idx: int, cells: Iterable[Cell]) -> None:
        self.idx: int = idx
        assert len(cells) == 9
        self.data: list[Cell] = cells
        self._cells: list[Cell] = self.data

        self._open: list[Cell] = [cell for cell in self.data if not cell.solved]
        self._closed: list[Cell] = [cell for cell in self.data if cell.solved]

        self._known: list[int] = []
        self._unknown: list[int] = []

        self._solved: bool = False

        self._strong_links: set[StrongLink] = set()
        self._conjugate_pairs: set[ConjugatePair] = set()

    @property
    def solved(self) -> bool:
        return self.is_solved()

    @solved.setter
    def solved(self) -> bool:
        self._solved = self.is_solved()

    @property
    def cells(self) -> list[Cell]:
        return self.data

    @property
    def open(self) -> list[Cell]:
        return [cell for cell in self.data if not cell.solved]

    @open.setter
    def open(self) -> list[Cell]:
        self._open = [cell for cell in self.data if not cell.solved]

    @property
    def closed(self) -> list[Cell]:
        return [cell for cell in self.data if cell.solved]

    @property
    def known(self) -> list[int]:
        return [c.solution for c in self.closed]

    @known.setter
    def known(self) -> list[int]:
        if self.closed:
            self._known = [c.solution for c in self.closed]

    @property
    def unknown(self) -> list[int]:
        return sorted(set(range(1, 10)) - set(self.known))

    @unknown.setter
    def unknown(self) -> list[int]:
        self._unknown = sorted(set(range(1, 10)) - set(self.known))

    @property
    def strong_links(self) -> list[StrongLink]:
        self._strong_links = self.get_strong_links()
        if not self._strong_links:
            return []
        return sorted(self._strong_links, key=lambda x: x.link)

    @strong_links.setter
    def strong_links(self) -> None:
        self._strong_links = self.get_strong_links()

    def __hash__(self) -> int:
        return hash((self.idx, *self.cells))

    def __eq__(self, other: Container) -> bool:
        return all([self.idx == other.idx, self.cells == other.cells])

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({', '.join(repr(c) for c in self.data)})"

    def __getitem__(self, i: int) -> Cell:
        """Converts the iterable container from 0-indexed to 1-indexed in order to more closely align
        with how the game functions.

        Args:
            i (int): The index to retrieve.

        Returns:
            Cell: The :class:`Cell` to return.
        """
        if i > 0:
            return self.data[i - 1]
        else:
            return self.data[i]

    def __iter__(self) -> Iterator[Cell]:
        yield from self.cells

    def index(self, cell: Cell) -> int:
        """Gets the index of a :class:`Cell` within the :class:`Container`.

        Args:
            cell (Cell): The :class:`Cell` for which to retrieve the index.

        Returns:
            int: Index of the :class:`Cell`, adjusted to be 1-index compatible.
        """
        return self.data.index(cell) + 1

    def is_solved(self) -> bool:
        """Checks if the :class:`Container` is solved.

        Returns:
            bool: :const:`True` if the :class:`Container` is open, else :class:`False`.
        """
        return all(
            [
                len(self.closed) == 9,
                all(c.solved for c in self._cells),
                len({c.solution for c in self._cells}) == 9,
            ]
        )

    def get_counts(self) -> Counter:
        """Returns the current counts of all remaining candidates across the :class:`Container`.

        Returns:
            Counter: Each candidate and the number of times it appears across the :class:`Container`.
        """
        return Counter(it.chain.from_iterable(cell.can for cell in self.open))

    def get_strong_links(self, len_filter: int | None = None) -> set[StrongLink]:
        """Builds :class:`StrongLink` objects for any candidate found in the :class:`Container`.

        Args:
            len_filter (int | None, optional): Minimum length of the :class:`Container` to consider for processing. Defaults to None.

        Returns:
            set[StrongLink]: :type:`Set` of :class:`StrongLink` objects.
        """
        for k, v in self.get_counts().items():
            if len_filter and v != len_filter:
                continue
            pairs: list[Cell] = []
            for cell in self.open:
                if k in cell:
                    pairs.append(cell)
            if len(pairs) != 2:
                continue

            p1, p2 = pairs[0], pairs[1]
            s_link = StrongLink(link=k, cell_1=p1, cell_2=p2)
            p1.strong_links.add(s_link)
            p2.strong_links.add(s_link)
            self._strong_links.add(s_link)

        return self._strong_links

    def get_conjugate_pairs(self) -> set[ConjugatePair]:
        """Builds :class:`ConjugatePair` objects for any candidate found in the :class:`Container`.

        Returns:
            set[ConjugatePair]: :type:`Set` of :class:`ConjugatePair` objects.
        """
        for k in self.get_counts():
            pairs: list[Cell] = []
            for cell in self.open:
                if k in cell and cell.bival:
                    pairs.append(cell)
            if len(pairs) != 2:
                continue

            p1, p2 = pairs[0], pairs[1]
            s_link = ConjugatePair(link=k, cell_1=p1, cell_2=p2)
            p1.conjugate_pairs.add(s_link)
            p2.conjugate_pairs.add(s_link)
            self._conjugate_pairs.add(s_link)

        return self._conjugate_pairs

    def group_by_house(self) -> dict[int, list[Cell]]:
        """Groups open :class:`Cell` objects by their respective :class:`House`.

        Returns:
            dict[int, list[Cell]]: :class:`House` index: :type:`list` of corresponding :class:`Cell`s.
        """
        groups: dict[int, list[Cell]] = defaultdict(list)

        for cell in self.open:
            groups[cell.house].append(cell)

        return groups


class Row[T](Container):
    @override
    def __init__(self, idx: int, cells: Iterable[Cell]) -> None:
        super().__init__(idx, cells)
        self.intersections: list[int] = self._get_intersections()
        """:class:`House` IDs intersecting the :class:`Column`."""

    def _get_intersections(self) -> list[int]:
        return sorted({c.house for c in self.cells})


class Column[T](Container):
    @override
    def __init__(self, idx: int, cells: Iterable[Cell]) -> None:
        super().__init__(idx, cells)
        self.intersections: list[int] = self._get_intersections()
        """:class:`House` IDs intersecting the :class:`Column`."""

    def _get_intersections(self) -> list[int]:
        return sorted({c.house for c in self.cells})


class House[T](Container):
    @override
    def __init__(self, idx: int, cells: Iterable[Cell]) -> None:
        super().__init__(idx, cells)
        self.row_intersections: list[int] = self._get_row_intersections()
        self.col_intersections: list[int] = self._get_col_intersections()

    def _get_row_intersections(self) -> list[int]:
        return sorted({c.row for c in self.cells})

    def _get_col_intersections(self) -> list[int]:
        return sorted({c.col for c in self.cells})


class Containers[C](UserList):
    """Top-level object representing the full collection of :class:`Row`, :class:`Column`, \
    and :class:`House` objects.

    ### Note:
        **1-indexed**.
    """

    def __init__(self, containers: Iterable[Row | Column | House]) -> None:
        self.data: Iterable[Container] = list(containers)
        self._open: Iterable[Container] = []
        self._closed: Iterable[Container] = []

        assert len(self.data) == 9

    def __getitem__(self, i: int) -> Container:
        if i > 0:
            return self.data[i - 1]
        else:
            return self.data[i]

    def __iter__(self) -> Iterator[Container]:
        yield from self.data

    @property
    def open(self) -> list[Container]:
        return [container for container in self if not container.solved]

    @open.setter
    def open(self) -> list[Container]:
        self._open = [container for container in self if not container.solved]

    @property
    def closed(self) -> list[Container]:
        return [container for container in self if container.solved]

    @closed.setter
    def closed(self) -> list[Container]:
        self._closed = [container for container in self if container.solved]


class Rows[C](Containers):
    def __init__(self, rows: list[Row]) -> None:
        super().__init__(rows)


class Columns[C](Containers):
    def __init__(self, columns: list[Column]) -> None:
        super().__init__(columns)


class Houses[C](Containers):
    def __init__(self, houses: list[House]) -> None:
        super().__init__(houses)


class Chutes[C](UserList):
    def __init__(self, containers: list[Chute]) -> None:
        self.data: list[Chute] = list(containers)
        self._open: list[Chute] = []
        self._closed: list[Chute] = []

        assert len(self.data) == 3

    def __getitem__(self, i: int) -> Container:
        if i > 0:
            return self.data[i - 1]
        else:
            return self.data[i]

    def __iter__(self) -> Iterator[Container]:
        yield from self.data

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(Containers=[{', '.join(repr(c) for c in self.data)}])"

    @property
    def open(self) -> list[Container]:
        return [container for container in self if not container.solved]

    @open.setter
    def open(self) -> list[Container]:
        self._open = [container for container in self if not container.solved]

    @property
    def closed(self) -> list[Container]:
        return [container for container in self if container.solved]

    @closed.setter
    def closed(self) -> list[Container]:
        self._closed = [container for container in self if container.solved]


class Ranks[U](Chutes):
    def __init__(self, containers: list[Row]) -> None:
        super().__init__(containers)


class Files[U](Chutes):
    def __init__(self, containers: list[Column]) -> None:
        super().__init__(containers)


class Chute[C](UserList):
    def __init__(self, idx: int, containers: list[Container]) -> None:
        self.idx: int = idx
        self.data: list[Container] = list(containers)
        self._open: list[Container] = []
        self._closed: list[Container] = []

        assert len(self.data) == 3

    def __getitem__(self, i: int) -> Container:
        if i > 0:
            return self.data[i - 1]
        else:
            return self.data[i]

    def __iter__(self) -> Iterator[Container]:
        yield from self.data

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(Containers=[{', '.join(repr(c) for c in self.data)}])"

    @property
    def open(self) -> list[Container]:
        return [container for container in self if not container.solved]

    @open.setter
    def open(self) -> list[Container]:
        self._open = [container for container in self if not container.solved]

    @property
    def closed(self) -> list[Container]:
        return [container for container in self if container.solved]

    @closed.setter
    def closed(self) -> list[Container]:
        self._closed = [container for container in self if container.solved]


class Rank[U](Chute):
    def __init__(self, idx: int, containers: list[Row]) -> None:
        super().__init__(idx, containers)


class File[U](Chute):
    def __init__(self, idx: int, containers: list[Column]) -> None:
        super().__init__(idx, containers)


@dataclass
class PhistomefelRing:
    outer: list[int]
    inner: list[int]

    outer_count: Counter | None = None
    inner_count: Counter | None = None

    def __post_init__(self) -> None:
        self.outer_count = Counter(self.outer)
        self.inner_count = Counter(self.inner)

    def compare(self) -> bool:
        return all(
            [
                len(self.inner) == len(self.outer),
                sorted(self.inner) == sorted(self.outer),
            ]
        )

    def diff(self) -> int:
        return abs(len(self.outer) - len(self.inner))

    def count_diff(self) -> dict[int, int]:
        diffs: dict[int, int] = {}

        for k, v in self.outer_count.items():
            if k not in self.inner_count:
                diffs[k] = v

            elif self.inner_count[k] != v:
                diffs[k] = v - self.inner_count[k]

        return diffs


@dataclass
class NumCounts:
    total: int
    open: int
    closed: int
    rows: int
    cols: int
    houses: int


class Number:
    def __init__(self, value: int) -> None:
        self.value = value
        self._open: list[Cell] = []
        self._closed: list[Cell] = []
        self._solved: bool = False
        self._counts: NumCounts = None
        self._strong_links: list[StrongLink] = []
        self._doubles: list[Container]

    @property
    def open(self) -> list[Cell]:
        return self._open

    @open.setter
    def open(self, containers: list[Container]) -> None:
        for con in containers:
            for c in con:
                if not c.solved and self.value in c:
                    self._open.append(c)

    @property
    def closed(self) -> list[Cell]:
        return self._closed

    @closed.setter
    def closed(self, containers: list[Container]) -> None:
        for con in containers:
            for c in con:
                if c.solved and self.value == c.solution:
                    self._closed.append(c)

    @property
    def solved(self) -> bool:
        return len(self.closed) == 9

    @property
    def strong_links(self) -> list[StrongLink]:
        return self._strong_links

    @strong_links.setter
    def strong_links(self, containers: list[Container]) -> None:
        for con in containers:
            if not con.strong_links:
                continue
            for sl in con.strong_links:
                if self.value == sl.link:
                    self._strong_links.append(sl)


@dataclass
class ContainerStats:
    solutions: int
    open: Counter
    known: list[int]
    unknown: list[int]


@dataclass
class Stats:
    solutions: dict[int, int]
    rows: dict[int, ContainerStats] = field(default_factory=dict)
    cols: dict[int, ContainerStats] = field(default_factory=dict)
    houses: dict[int, ContainerStats] = field(default_factory=dict)
