import itertools as it
from collections import Counter
from collections.abc import Generator, Iterable
from typing import TYPE_CHECKING

from ..objects.containers import Orient
from ..utils import set_log
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique
from .unique_rectangles.utils import get_orientation

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.aux_containers import StrongLink


class TwoStringKite(Technique):
    """Callable object to find Two String Kites.

    Args:
        s_links (dict[int, set[StrongLink]]): :type:`dict` with key of type :type:`int` and values of type :type:`set` of :class:`StrongLink` objects to search for Two String Kites.
    """

    def __init__(self, s_links: dict[int, set[StrongLink]]) -> None:
        super().__init__(s_links)
        self.s_links = s_links

    def __call__(self) -> Generator[Result]:
        for i, links in self.s_links.items():
            if len(links) < 2:
                continue
            yield from self.two_string_kite(i, links)

    def two_string_kite(self, i: int, links: set[StrongLink]) -> Generator[Result]:
        for c1, c2, c3, c4 in it.combinations(links, r=4):
            c1: Cell
            c2: Cell
            c3: Cell
            c4: Cell
            all_cells: tuple[Cell] = (c1, c2, c3, c4)

            row_wise: set[Cell] = self.get_sl(i, all_cells, Orient.ROW)
            if row_wise is None:
                continue
            col_wise: set[Cell] = self.get_sl(i, all_cells, Orient.COLUMN)
            if col_wise is None:
                continue

            if len(row_wise ^ col_wise) != 4:
                continue

            pivot: set[Cell] = self.get_pivot(i, all_cells)
            if pivot is None:
                continue

            pincers: set[Cell] = set(all_cells) - pivot

            if len(pincers) != 2:
                continue

            p1, p2 = pincers

            intersection: set[Cell] = {
                c for c in p1.sightline.open if all([i in c, c.sees(p2), c not in all_cells])
            } & {c for c in p2.sightline.open if all([i in c, c.sees(p1), c not in all_cells])}

            if not intersection or len(intersection) != 1:
                continue

            if len(pivot ^ pincers) != 4:
                continue

            set_log(
                msg=f"{'\n'.join(repr(c) for c in pivot)}\n{'\n'.join(repr(c) for c in pincers)}", fn="two_string_kite"
            )
            set_log(msg=f"Removing {i} from {next(iter(intersection))!r}", fn="two_string_kite")

            yield Excluded(intersection, {i})

        yield NoOp()

    def get_sl(self, i: int, cells: Iterable[Cell], orientation: Orient) -> set[Cell] | None:
        for c1, c2 in it.combinations((c for c in cells if i in c), r=2):
            if c1.shares_house(c2):
                continue

            orient: Orient = get_orientation(c1, c2)

            if orient != orientation:
                continue

            match orient:
                case Orient.ROW:
                    sl: Counter = c1.sightline.row.get_counts()
                case Orient.COLUMN:
                    sl: Counter = c1.sightline.col.get_counts()
                case _:
                    continue

            if sl.get(i) != 2:
                continue

            return {c1, c2}
        return None

    def get_pivot(self, i: int, cells: Iterable[Cell]) -> set[Cell] | None:
        for c1, c2 in it.combinations((c for c in cells if i in c), r=2):
            if c1.shares_house(c2) and not (c1.shares_row(c2) or c1.shares_col(c2)):
                return {c1, c2}
        return None
