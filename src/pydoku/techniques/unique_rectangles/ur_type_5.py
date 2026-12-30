""":class:`UniqueRectangleType5` checks the :class:`Board` for a Unique Rectangle Type 5."""

import itertools as it
from collections.abc import Generator, Iterable

import more_itertools as mi

from ...objects.cell import Cell
from ...objects.containers import Column, Orient, Row
from ...utils import set_log
from ...utils.result import Excluded, NoOp, Result
from ..technique import Technique
from .utils import get_orientation


class UniqueRectangleType5(Technique):
    """Callable class to check for Unique Rectangle Type 5.

    Attributes:
        containers (list[Row | Column]): :type:`list` of open :class:`Row` and :class:`Column` objects.
    """

    def __init__(self, containers: Iterable[Row | Column]) -> None:
        super().__init__(containers)
        self.containers: Iterable[Row | Column] = containers

    def __call__(self) -> Generator[Result]:
        """Runs the basic sorting iterations for dicovering Unique Rectangle Type 5 exclusions.

        Yields:
            Generator[Result]: Yields either :class:`NoOp` if nothing found or :class:`Excluded` if exclusions are found.
        """
        for container in self.containers:
            bivals: Iterable[Cell] = [c for c in container if c.bival]
            if not bivals:
                continue
            pairs: Iterable[Cell] = list(
                it.chain.from_iterable(
                    (
                        (c, bi)
                        for c in bi.sightline.open
                        if all([c.shares_house(bi), set(c.can) > set(bi.can), (c.shares_row(bi) or c.shares_col(bi))])
                    )
                    for bi in bivals
                )
            )

            if not pairs:
                continue

            for p1, p2 in pairs:
                p1: Cell
                p2: Cell
                if p1.idx == p2.idx or not p1.shares_house(p2):
                    continue

                yield self.type_5(p1, p2)

            yield NoOp()

    def type_5(self, p1: Cell, p2: Cell) -> Excluded | NoOp:
        """Filters bivalue cell pairs to discover Unique Rectangle Type 5 candidates.

        Args:
            p1 (Cell): :class:`Cell` 1 of a pair of Bivalue Cells.
            p2 (Cell): :class:`Cell` 2 of a pair of Bivalue Cells.

        Returns:
            Excluded | NoOp: Returns :class:`Excluded` is exclusions are discovered, else :class:`NoOp`.
        """
        t1, t2 = None, None
        orient: Orient = get_orientation(p1, p2)

        if orient == Orient.ROW:
            t1_sl = [
                c
                for c in p1.sightline.col.open
                if (c.can == p1.can or c.can == p2.can) and c.idx not in [p1.idx, p2.idx]
            ]
            t2_sl = [
                c
                for c in p2.sightline.col.open
                if (c.can == p1.can or c.can == p2.can) and c.idx not in [p1.idx, p2.idx]
            ]
        else:
            t1_sl = [
                c
                for c in p1.sightline.row.open
                if (c.can == p1.can or c.can == p2.can) and c.idx not in [p1.idx, p2.idx]
            ]
            t2_sl = [
                c
                for c in p2.sightline.row.open
                if (c.can == p1.can or c.can == p2.can) and c.idx not in [p1.idx, p2.idx]
            ]

        if not (t1_sl or t2_sl):
            return NoOp()

        if len(t1_sl) >= 1:
            t1 = mi.first(t1_sl)
        else:
            return NoOp()

        if len(t2_sl) >= 1:
            t2 = mi.first(t2_sl)
        else:
            return NoOp()

        if not (t1 and t2):
            return NoOp()

        if not t1.shares_house(t2) and (t1.shares_col(t2) or t1.shares_row(t2)):
            return NoOp()

        targets: list[Cell] = [p1, p2, t1, t2]

        if (
            len({p1.row, p1.row, t1.row, t2.row}) != 2
            or len({p1.col, p2.col, t1.col, t2.col}) != 2
            or len({p1.house, p2.house, t1.house, t2.house}) != 2
        ):
            return NoOp()

        if not mi.all_unique(targets, key=lambda x: x.idx):
            return NoOp()

        bival = [c for c in targets if c.bival]
        if not bival:
            return NoOp()

        biv = mi.first(bival)

        target_union: set[int] = set(p1.can) | set(p2.can) | set(t1.can) | set(t2.can)

        if not any(c.bival for c in targets):
            return NoOp()

        if not mi.all_equal(c for c in targets if c.bival):
            return NoOp()

        diff = target_union - set(biv.can)

        if len(diff) != 1:
            return NoOp()

        others = [t for t in targets if not t.bival]
        all_sl = mi.flatten(c.sightline.open for c in others)

        intersects = set()
        for cell in all_sl:
            if all(cell.sees(o) and next(iter(diff)) in cell and cell not in targets for o in others):
                intersects.add(cell)

        if not intersects:
            return NoOp()

        set_log(
            msg=f"{', '.join(str(i) for i in diff)}\n\t{'\n\t'.join(repr(c) for c in targets)}",
            fn="unique_rectangle_type_5",
        )

        return Excluded(intersects, diff)
