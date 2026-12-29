import itertools as it
from collections.abc import Generator
from typing import TYPE_CHECKING

import more_itertools as mi

from ..utils import set_excluded, set_log
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique
from .unique_rectangles.utils import get_orientation, get_sl

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.aux_containers import StrongLink
    from ..objects.containers import Orient


class Skyscraper(Technique):
    """Callable object to find Skyscrapers.

    Args:
        s_links (dict[int, set[StrongLink]]): :type:`dict` with key of type :type:`int` and values of type :type:`set` of :class:`StrongLink` objects to search for Skyscrapers.
    """

    def __init__(self, s_links: dict[int, set[StrongLink]]) -> None:
        super().__init__(s_links)
        self.s_links = s_links

    def __call__(self) -> Generator[Result]:
        for i, links in self.s_links.items():
            yield from self.get_skyscraper(i, links)

    def get_skyscraper(self, i: int, links: set[StrongLink]) -> Generator[Result]:
        for c1, c2 in it.combinations(links, r=2):
            c1: Cell
            c2: Cell

            orient: Orient = get_orientation(c1, c2)
            if not orient:
                continue

            c1_sl: set[Cell] = {c for c in get_sl(c1, orient.flip(), True) if i in c} - {c1, c2}
            if len(c1_sl) != 1:
                continue

            c2_sl: set[Cell] = {c for c in get_sl(c2, orient.flip(), True) if i in c} - {c1, c2}
            if len(c2_sl) != 1:
                continue

            t1, t2 = mi.flatten([c1_sl, c2_sl])

            if not (t1 and t2):
                continue

            if t1.sees(t2):
                continue

            target_cells: tuple[Cell] = (c1, c2, t1, t2)

            intersection: set[Cell] = {
                c for c in t1.sightline.open if all([i in c, c.sees(t2), c not in target_cells])
            } & {c for c in t2.sightline.open if all([i in c, c.sees(t1), c not in target_cells])}

            if not intersection:
                continue

            set_log(msg=f"Removing {i} from {set_excluded(intersection)}", fn="skyscraper")

            yield Excluded(intersection, {i})

        yield NoOp()
