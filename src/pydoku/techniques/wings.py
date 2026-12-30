import itertools as it
from collections.abc import Generator
from typing import TYPE_CHECKING

import more_itertools as mi

from ..utils import set_log
from ..utils.policies import Policy
from ..utils.result import Excluded, NoOp, Result
from .technique import Technique

if TYPE_CHECKING:
    from ..objects import Cell
    from ..objects.aux_containers import StrongLink
    from ..objects.containers import Container


class XWing(Technique):
    def __init__(self, containers: list[Container], container_type: str) -> None:
        super().__init__(containers)
        self.containers = containers
        self.container_type = container_type

    def __call__(self) -> Generator[Result]:
        links: list[StrongLink] = list(mi.flatten(con.get_strong_links() for con in self.containers))
        if not links:
            return NoOp()

        for link_1, link_2 in it.product(links, repeat=2):
            if link_1.link != link_2.link or link_1 == link_2:
                continue

            if not Policy.is_x_wing_candidate(link_1, link_2, self.container_type):
                continue

            to_exclude: set[int] = {link_1.link}
            exclusion_cells: list[Cell] = []

            cell_1, cell_2 = link_1.get_cells()
            cell_3, cell_4 = link_2.get_cells()
            candidates: list[Cell] = [cell_1, cell_2, cell_3, cell_4]

            match self.container_type:
                case "row":
                    for cell in candidates:
                        exclusion_cells.extend([c for c in cell.sightline.col.open if link_1.link in c])
                case "col":
                    for cell in candidates:
                        exclusion_cells.extend([c for c in cell.sightline.row.open if link_1.link in c])

            exclusions: set[Cell] = set(exclusion_cells) - set(candidates)

            if not (exclusions and to_exclude):
                continue

            set_log(
                f"{', '.join(str(i) for i in to_exclude)}\n\t{'\n\t'.join(repr(c) for c in exclusions)}",
                fn="x_wing",
            )

            yield Excluded(exclusions, to_exclude)

        yield NoOp()


class YWing(Technique):
    def __init__(self, bivals: list[Cell]) -> None:
        super().__init__(bivals)
        self.bivals = bivals

    def __call__(self) -> Generator[Result]:
        for pivot in self.bivals:
            if len(pivot) != 2:
                continue
            pivot_sl: set[Cell] = {
                cell for cell in pivot.sightline.open if cell.bival and not set(cell.can) <= set(pivot.can)
            }

            for pin1, pin2 in it.product(pivot_sl, repeat=2):
                if any(
                    [
                        pivot in [pin1, pin2],
                        pin1 == pin2,
                        pin1.sees(pin2),
                    ]
                ):
                    continue

                counts: set[int] = set(mi.flatten(c.can for c in [pin1, pin2]))
                if len(counts) != 3 or not set(pivot.can) < counts:
                    continue

                exclusion_candidate: int = next(iter(counts - set(pivot.can)))

                intersection: set[Cell] = {
                    c for c in pin1.sightline.open if exclusion_candidate in c and c != pivot
                } & {c for c in pin2.sightline.open if exclusion_candidate in c and c != pivot}

                if not (intersection and exclusion_candidate):
                    continue

                set_log(f"{exclusion_candidate}\n\t{pivot!r}\n\t{pin1!r}\n\t{pin2!r}", fn="y_wing")

                yield Excluded(intersection, [exclusion_candidate])

            yield NoOp()


class XYZWing(Technique):
    def __init__(self, trivals: list[Cell]) -> None:
        super().__init__(trivals)
        self.trivals = trivals

    def __call__(self) -> Generator[Result]:
        for pivot in self.trivals:
            house: list[Cell] = pivot.sightline.house.open
            if len(house) < 3:
                continue

            house_bivals: list[Cell] = [c for c in house if c.bival and set(c.can) < set(pivot.can)]

            outer: list[Cell] = mi.flatten([pivot.sightline.row.open, pivot.sightline.col.open])
            outer_bivals: list[Cell] = [
                c for c in outer if c.bival and set(c.can) < set(pivot.can) and c.house != pivot.house
            ]

            for pin1, pin2 in it.product(house_bivals, outer_bivals):
                if any([pivot in [pin1, pin2], pin1.sees(pin2), pin1 == pin2]):
                    continue

                exclusion_candidate: int = next(iter(set(pin1.can) & set(pin2.can)))

                intersection: set[Cell] = {
                    c for c in house if all([c.sees(pin1), c.sees(pin2), exclusion_candidate in c, not c.equals(pivot)])
                }

                if not (intersection and exclusion_candidate):
                    continue

                set_log(f"{exclusion_candidate}\n\t{pivot!r}\n\t{pin1!r}\n\t{pin2!r}", fn="xyz_wing")

                yield Excluded(intersection, [exclusion_candidate])

            yield NoOp()
