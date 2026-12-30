import itertools as it
import logging
from collections import defaultdict
from collections.abc import Callable, Iterable
from functools import singledispatchmethod
from pathlib import Path
from types import NoneType
from typing import Self

import more_itertools as mi
import networkx as nx

from ..techniques import *
from ..utils import MultipleSolutionError, set_log, set_result
from ..utils.cache import Cache
from ..utils.construct_board import construct_cells, load_puzzle, set_board
from ..utils.display import display_board, display_verify
from ..utils.result import Excluded, NoOp, Solved
from .cell import Cell
from .containers import *

type Puzzle = list[int]
"""Generic puzzle type alias"""


class Board:
    def __init__(self, puzzle: Puzzle | None = None) -> None:

        self.populated: bool = False
        self.cells: list[Cell] = [Cell(idx=i, coords=c) for i, c in enumerate(construct_cells(), 1)]

        self.index: dict[int, Cell] = {c.idx: c for c in self.cells}

        self.ctx: Cache = Cache()

        if puzzle:
            self.board = set_board(self.index.values(), list(mi.flatten(puzzle)))

        self.rows: Rows = Rows(
            Row(idx=i, cells=list(cells))
            for i, cells in enumerate(it.batched(sorted(self.cells, key=lambda x: x.row), 9), 1)
        )

        self.columns: Columns = Columns(
            Column(idx=i, cells=list(cells))
            for i, cells in enumerate(
                it.batched(sorted(self.cells, key=lambda x: x.col), 9),
                1,
            )
        )

        self.houses: Houses = Houses(
            House(idx=i, cells=list(cells))
            for i, cells in enumerate(
                it.batched(sorted(self.cells, key=lambda x: x.house), 9),
                1,
            )
        )

        self.ranks: Ranks[Rank] = Ranks(
            Rank(idx=i, containers=c)
            for i, c in enumerate(
                it.batched(sorted(self.rows), 3),
                1,
            )
        )
        self.files: Files[Ranks] = Files(
            File(idx=i, containers=c)
            for i, c in enumerate(
                it.batched(sorted(self.columns), 3),
                1,
            )
        )

        self.containers: Containers = list(mi.flatten([self.rows, self.columns, self.houses]))

        self._open: Containers = self.rows.open + self.columns.open + self.houses.open

        self._stats: Stats = self._gather_stats()

        self._phistomefel_ring: PhistomefelRing = None
        self._bivals: set[Cell] = set()
        self._get_all_bival_cells()

    @property
    def open(self) -> Containers:
        return list(self._open)

    @open.setter
    def open(self) -> Containers:
        self._open = mi.flatten(self.rows.open + self.columns.open + self.houses.open)

    @property
    def phistomefel_ring(self) -> PhistomefelRing:
        return self._set_phistomefel_ring()

    @property
    def bivals(self) -> list[Cell]:
        return sorted(self._get_all_bival_cells(), key=lambda c: (c.row, c.col, c.house))

    @property
    def stats(self) -> Stats:
        return self._gather_stats()

    def set_puzzle(self, puzzle_path: str, level: str, num: int) -> None:
        puzzle: Puzzle = load_puzzle(Path(puzzle_path), level=level, puzzle=num)
        set_board(self.index.values(), puzzle)

    @classmethod
    def from_puzzle(cls, puzzle_path: str, level: str, num: int) -> Self:
        puzzle: Puzzle = load_puzzle(Path(puzzle_path), level=level, puzzle=num)
        board = cls()
        set_board(board.index.values(), puzzle)
        return board

    @classmethod
    def with_puzzle(cls, puzzle: list[list[int]]) -> Self:
        board = cls()
        set_board(board.index.values(), puzzle)
        return board

    def _set_phistomefel_ring(self) -> PhistomefelRing:
        col_1, col_2, col_8, col_9 = (
            self.columns[1],
            self.columns[2],
            self.columns[8],
            self.columns[9],
        )
        outer_range = [1, 2, 8, 9]
        outer_cells = (
            [col_1[i] for i in outer_range]
            + [col_2[i] for i in outer_range]
            + [col_8[i] for i in outer_range]
            + [col_9[i] for i in outer_range]
        )
        row_3, row_7, house_4, house_6 = (
            self.rows[3],
            self.rows[7],
            self.houses[4],
            self.houses[6],
        )
        row_range = range(3, 8)
        inner_cells = (
            [row_3[i] for i in row_range]
            + [row_7[i] for i in row_range]
            + [house_4[i] for i in [3, 6, 9]]
            + [house_6[i] for i in [1, 4, 7]]
        )

        return PhistomefelRing(
            outer=[c.solution for c in outer_cells if c.solved],
            inner=[c.solution for c in inner_cells if c.solved],
        )

        # return phistomefel_ring

    @singledispatchmethod
    def get_cell_sightline(self, cell: Cell, open: bool = False) -> Sightline:
        if not open:
            sightline = Sightline(
                idx=cell.idx,
                row=self.rows[cell.row],
                col=self.columns[cell.col],
                house=self.houses[cell.house],
            )
            cell.sightline = sightline
            return sightline
        return Sightline(
            idx=cell.idx,
            row=self.rows[cell.row].open,
            col=self.columns[cell.col].open,
            house=self.houses[cell.house].open,
        )

    @get_cell_sightline.register(NoneType)
    def _(self, _: NoneType, __: bool = False) -> Iterable[Sightline]:
        return (
            Sightline(
                idx=c.idx,
                row=self.rows[c.row],
                col=self.columns[c.col],
                house=self.houses[c.house],
            )
            for c in self.cells
        )

    def populate(self) -> None:
        cell_sls: Iterable[Sightline] = self.get_cell_sightline(None)

        sl: Sightline
        for sl in cell_sls:
            cell: Cell = self.index[sl.idx]
            if cell.solved:
                continue
            known: set[int] = {
                c.solution for c in mi.flatten([sl.row.cells, sl.col.cells, sl.house.cells]) if c.solution is not None
            }

            cell.exc = known
            cell.can = set(range(1, 10)) - known

        for cell in self.cells:
            cell.sightline = self.get_cell_sightline(cell)

    def _get_all_bival_cells(self) -> list[Cell]:
        for con in self.open:
            con.get_strong_links()

        for c in self.index.values():
            if c.bival and not c.solved:
                self._bivals.add(c)

        return self._bivals

    def _set_container_stats(self, container: Container) -> ContainerStats:
        if len(container.known) != len(set(container.known)):
            raise MultipleSolutionError(
                f"{container.__class__.__name__}.{container.idx} has multiple solutions -> {container.known}"
            )
        return ContainerStats(
            solutions=len([c for c in container if c.solved]),
            open=container.get_counts(),
            known=container.known,
            unknown=container.unknown,
        )

    def _gather_stats(self) -> Stats:
        solutions = {i: 0 for i in range(1, 10)}
        rows, cols, houses = {}, {}, {}
        for cell in self.index.values():
            if cell.solved:
                solutions[cell.solution] += 1

        rows = {row.idx: self._set_container_stats(row) for row in self.rows}
        cols = {col.idx: self._set_container_stats(col) for col in self.columns}
        houses = {house.idx: self._set_container_stats(house) for house in self.houses}

        return Stats(solutions=solutions, rows=rows, cols=cols, houses=houses)

    def link_strong_links(self) -> list[tuple[int, nx.Graph]]:
        chains: list[nx.Graph] = []
        self._get_all_bival_cells()

        for cell in self.index.values():
            if not cell.strong_links:
                continue

            chain: nx.Graph = nx.Graph()
            for sl in cell.strong_links:
                chain.add_weighted_edges_from([(*sl.get_cells(), sl.link)])
            chains.append((sl.link, chain))

        return chains

    @singledispatchmethod
    def evaluate_result(self, _: NoOp) -> None:
        pass

    @evaluate_result.register(Solved)
    def _(self, result: Solved) -> None:
        set_log(
            msg=f"Setting solution {set_result(result)}",
            level=logging.DEBUG,
            fn="evaluate_result",
        )
        if result.cell.sightline.propagate(result.cell.solution):
            self.naked_single()

    @evaluate_result.register(Excluded)
    def _(self, result: Excluded) -> None:
        for cell, num in it.product(result.cells, result.to_exclude):
            set_log(
                msg=f"Removing `{num}` from Cell({cell.pos})",
                level=logging.DEBUG,
                fn="evaluate_result",
            )
            cell.pop(num)

    def verify(self) -> bool:
        return all([(con.solved for con in self.containers), self.phistomefel_ring.compare()])

    def show(self, verify: bool = True, *, print_verify: bool = False) -> None:
        if print_verify:
            display_verify(self)

        if verify:
            print(f"\n{self.verify()}")

        display_board(self)

    def cleanup(func: Callable[...]) -> None:
        def wrapper(self) -> Callable[[None], bool]:
            set_log(msg=f"Entering {func.__name__}", level=logging.DEBUG, fn="cleanup")
            res: bool = func(self)

            if res is True:
                self._get_all_bival_cells()
                self._gather_stats()
            set_log(msg=f"Exiting {func.__name__}", level=logging.DEBUG, fn="cleanup")
            return res

        return wrapper

    def naked_single(self) -> bool:
        result: bool = False

        for ns in NakedSingle(c for c in self.index.values() if len(c) == 1):
            self.evaluate_result(ns)
            if not isinstance(ns, NoOp):
                set_log(
                    msg=f"Set {set_result(ns)}",
                    fn="naked_single",
                )
                result = True

        return result

    def hidden_single(self) -> bool:
        result: bool = False

        for container in self.open:
            for hs in HiddenSingle(container):
                hs: Solved | NoOp
                self.evaluate_result(hs)
                if not isinstance(hs, NoOp):
                    set_log(
                        msg=f"Set {set_result(hs)}",
                        fn="hidden_single",
                    )
                    result = True

        return result

    @cleanup
    def naked_double(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) < 4:
                continue
            for nd in NakedDouble(container, self.ctx):
                nd: Excluded | NoOp
                self.evaluate_result(nd)
                if not isinstance(nd, NoOp):
                    self.ctx.set("naked_double", nd.index)
                    self.ctx.set("hidden_double", nd.index)
                    set_log(
                        msg=set_result(nd),
                        fn="naked_double",
                    )
                    result = True

        return result

    @cleanup
    def hidden_double(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) < 4:
                continue
            for hd in HiddenDouble(container, self.ctx):
                hd: Excluded | NoOp
                self.evaluate_result(hd)
                if not isinstance(hd, NoOp):
                    self.ctx.set("hidden_double", hd.index)
                    self.ctx.set("naked_double", hd.index)
                    set_log(
                        msg=set_result(hd),
                        fn="hidden_double",
                    )
                    result = True

        return result

    @cleanup
    def naked_triple(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) <= 4:
                continue
            for nt in NakedTriple(container, self.ctx):
                nt: Excluded | NoOp
                self.evaluate_result(nt)
                if not isinstance(nt, NoOp):
                    self.ctx.set("naked_triple", nt.index)
                    self.ctx.set("hidden_triple", nt.index)
                    set_log(
                        msg=set_result(nt),
                        fn="naked_triple",
                    )
                    result = True

        return result

    @cleanup
    def hidden_triple(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) <= 5:
                continue
            for ht in HiddenTriple(container, self.ctx):
                ht: Excluded | NoOp
                self.evaluate_result(ht)
                if not isinstance(ht, NoOp):
                    self.ctx.set("hidden_triple", ht.index)
                    self.ctx.set("naked_triple", ht.index)
                    set_log(
                        msg=set_result(ht),
                        fn="hidden_triple",
                    )
                    result = True

        return result

    @cleanup
    def pointing_tuple(self) -> bool:
        result: bool = False

        houses: list[House] = [house for house in self.houses if not house.solved]
        for house in houses:
            rows = [self.rows[i] for i in house.row_intersections if not self.rows[i].solved and len(self.rows[i]) >= 3]
            for pt in PointingTuple(house, rows, self.ctx):
                pt: Excluded | NoOp
                self.evaluate_result(pt)
                if not isinstance(pt, NoOp):
                    self.ctx.set("pointing_tuple", pt.index)
                    set_log(
                        msg=set_result(pt),
                        fn="pointing_tuple",
                    )
                    result = True

            cols = [
                self.columns[i]
                for i in house.col_intersections
                if not self.columns[i].solved and len(self.columns[i]) >= 3
            ]
            for pt in PointingTuple(house, cols, self.ctx):
                pt: Excluded | NoOp
                self.evaluate_result(pt)
                if not isinstance(pt, NoOp):
                    self.ctx.set("pointing_tuple", pt.index)
                    set_log(
                        msg=set_result(pt),
                        fn="pointing_tuple",
                    )
                    result = True

        return result

    @cleanup
    def locked_candidate(self) -> bool:
        result: bool = False

        containers = self.rows.open + self.columns.open
        for lc in LockedCandidate(containers, self.houses, self.ctx):
            lc: Excluded | NoOp
            self.evaluate_result(lc)
            if not isinstance(lc, NoOp):
                self.ctx.set("locked_candidate", lc.index)
                set_log(
                    msg=set_result(lc),
                    fn="locked_candidate",
                )
                result = True

        return result

    @cleanup
    def x_wing(self) -> bool:
        result = False
        self._get_all_bival_cells()

        rows: list[Row] = [row for row in self.rows if not row.solved]
        cols: list[Column] = [col for col in self.columns if not col.solved]

        for xw in XWing(rows, "row"):
            self.evaluate_result(xw)
            if not isinstance(xw, NoOp):
                xw: Excluded
                set_log(
                    msg=set_result(xw),
                    fn="x_wing",
                )
                result = True

        for xw in XWing(cols, "col"):
            self.evaluate_result(xw)
            if not isinstance(xw, NoOp):
                xw: Excluded
                set_log(
                    msg=set_result(xw),
                    fn="x_wing",
                )
                result = True

        return result

    @cleanup
    def y_wing(self) -> bool:
        result = False
        self._get_all_bival_cells()

        for yw in YWing(self.bivals):
            self.evaluate_result(yw)
            if not isinstance(yw, NoOp):
                yw: Excluded
                set_log(
                    msg=set_result(yw),
                    fn="y_wing",
                )
                result = True

        return result

    @cleanup
    def xyz_wing(self) -> bool:
        result = False

        for xyzw in XYZWing(c for c in self.index.values() if len(c) == 3 and not c.solved):
            self.evaluate_result(xyzw)
            if not isinstance(xyzw, NoOp):
                xyzw: Excluded
                set_log(
                    msg=set_result(xyzw),
                    fn="xyz_wing",
                )
                result = True

        return result

    @cleanup
    def naked_quadruple(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) <= 6:
                continue
            for nq in NakedQuadruple(container, self.ctx):
                self.evaluate_result(nq)
                if not isinstance(nq, NoOp):
                    nq: Excluded
                    self.ctx.set("naked_quadruple", nq.index)
                    self.ctx.set("hidden_quadruple", nq.index)
                    set_log(
                        msg=set_result(nq),
                        fn="naked_quadruple",
                    )
                    result = True

        return result

    @cleanup
    def hidden_quadruple(self) -> bool:
        result: bool = False

        for container in self.open:
            if len(container.open) <= 6:
                continue
            for hq in HiddenQuadruple(container):
                self.evaluate_result(hq)
                if not isinstance(hq, NoOp):
                    hq: Excluded
                    self.ctx.set("hidden_quadruple", hq.index)
                    self.ctx.set("naked_quadruple", hq.index)
                    set_log(
                        msg=set_result(hq),
                        fn="hidden_quadruple",
                    )
                    result = True

        return result

    @cleanup
    def avoidable_rectangle(self) -> bool:
        result: bool = False

        files: tuple[File] = it.combinations(self.files, r=2)
        ranks: tuple[Rank] = it.combinations(self.ranks, r=2)

        for ar in AvoidableRectangle(it.chain.from_iterable([files, ranks])):
            self.evaluate_result(ar)
            if not isinstance(ar, NoOp):
                ar: Excluded
                set_log(
                    msg=set_result(ar),
                    fn="avoidable_rectangle",
                )
                result = True

        return result

    @cleanup
    def swordfish(self) -> bool:
        result: bool = False

        for sf in Swordfish(
            (c for c in self.index.values() if not c.solved),
            (c for c, s in self.stats.solutions.items() if s <= 6),
            Orient.ROW,
        ):
            self.evaluate_result(sf)
            if not isinstance(sf, NoOp):
                set_log(
                    msg=set_result(sf),
                    fn="swordfish",
                )
                result = True

        for sf in Swordfish(
            (c for c in self.index.values() if not c.solved),
            (c for c, s in self.stats.solutions.items() if s <= 6),
            Orient.COLUMN,
        ):
            self.evaluate_result(sf)
            if not isinstance(sf, NoOp):
                set_log(
                    msg=set_result(sf),
                    fn="swordfish",
                )
                result = True

        return result

    @cleanup
    def jellyfish(self) -> bool:
        result: bool = False

        for jf in Jellyfish(
            (c for c in self.index.values() if not c.solved),
            (c for c, s in self.stats.solutions.items()),
            Orient.ROW,
        ):
            self.evaluate_result(jf)
            if not isinstance(jf, NoOp):
                set_log(
                    msg=set_result(jf),
                    fn="jellyfish",
                )
                result = True

        for jf in Jellyfish(
            (c for c in self.index.values() if not c.solved),
            (c for c, s in self.stats.solutions.items()),
            Orient.COLUMN,
        ):
            self.evaluate_result(jf)
            if not isinstance(jf, NoOp):
                set_log(
                    msg=set_result(jf),
                    fn="jellyfish",
                )
                result = True

        return result

    @cleanup
    def hidden_rectangle_type_1(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        houses: Iterable[House] = [
            house for house in self.houses.open if any(v == 2 for v in house.get_counts().values())
        ]

        for hr in HiddenRectangleType1(houses):
            self.evaluate_result(hr)
            if not isinstance(hr, NoOp):
                set_log(
                    msg=set_result(hr),
                    fn="hidden_rectangle_type_1",
                )
                result = True

        return result

    @cleanup
    def hidden_rectangle_type_2(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        houses: Iterable[House] = [
            house for house in self.houses.open if any(v == 2 for v in house.get_counts().values())
        ]

        for hr in HiddenRectangleType2(houses):
            self.evaluate_result(hr)
            if not isinstance(hr, NoOp):
                set_log(
                    msg=set_result(hr),
                    fn="hidden_rectangle_type_2",
                )
                result = True

        return result

    @cleanup
    def hidden_rectangle_type_3(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        houses: Iterable[House] = [
            house for house in self.houses.open if any(v == 2 for v in house.get_counts().values())
        ]
        for hr in HiddenRectangleType3(houses):
            self.evaluate_result(hr)
            if not isinstance(hr, NoOp):
                set_log(
                    msg=set_result(hr),
                    fn="hidden_rectangle_type_3",
                )
                result = True

        return result

    @cleanup
    def hidden_rectangle_type_4(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        houses: Iterable[House] = [
            house for house in self.houses.open if any(v == 2 for v in house.get_counts().values())
        ]
        for hr in HiddenRectangleType4(houses):
            self.evaluate_result(hr)
            if not isinstance(hr, NoOp):
                set_log(
                    msg=set_result(hr),
                    fn="hidden_rectangle_type_4",
                )
                result = True

        return result

    @cleanup
    def unique_rectangle_type_1(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        files: tuple[File] = it.combinations(self.files, r=2)
        ranks: tuple[Rank] = it.combinations(self.ranks, r=2)

        for ur in UniqueRectangleType1(it.chain.from_iterable([files, ranks])):
            self.evaluate_result(ur)
            if not isinstance(ur, NoOp):
                ur: Excluded | Solved
                set_log(
                    msg=set_result(ur),
                    fn="unique_rectangle_type_1",
                )
                result = True

        return result

    @cleanup
    def unique_rectangle_type_2(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        files: tuple[File] = it.combinations(self.files, r=2)
        ranks: tuple[Rank] = it.combinations(self.ranks, r=2)

        for ur in UniqueRectangleType2(it.chain.from_iterable([files, ranks])):
            self.evaluate_result(ur)
            if not isinstance(ur, NoOp):
                ur: Excluded
                set_log(
                    msg=set_result(ur),
                    fn="unique_rectangle_type_2",
                )
                result = True

        return result

    @cleanup
    def unique_rectangle_type_3(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        rows: list[Row] = [row.open for row in self.rows]
        cols: list[Column] = [col.open for col in self.columns]

        for ur in UniqueRectangleType3(it.chain.from_iterable([rows, cols])):
            self.evaluate_result(ur)
            if not isinstance(ur, NoOp):
                ur: Excluded
                set_log(
                    msg=set_result(ur),
                    fn="unique_rectangle_type_3",
                )
                result = True

        return result

    @cleanup
    def unique_rectangle_type_4(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        rows: list[Row] = [row.open for row in self.rows]
        cols: list[Column] = [col.open for col in self.columns]

        for ur in UniqueRectangleType4(it.chain.from_iterable([rows, cols])):
            self.evaluate_result(ur)
            if not isinstance(ur, NoOp):
                ur: Excluded
                set_log(
                    msg=set_result(ur),
                    fn="unique_rectangle_type_4",
                )
                result = True

        return result

    @cleanup
    def unique_rectangle_type_5(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        rows: list[Row] = [row.open for row in self.rows]
        cols: list[Column] = [col.open for col in self.columns]

        for ur in UniqueRectangleType5(it.chain.from_iterable([rows, cols])):
            self.evaluate_result(ur)
            if not isinstance(ur, NoOp):
                ur: Excluded
                set_log(
                    msg=set_result(ur),
                    fn="unique_rectangle_type_5",
                )
                result = True

        return result

    @cleanup
    def skyscraper(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        s_links: dict[int, set[StrongLink]] = defaultdict(set)

        all_links: Iterable[StrongLink] = mi.flatten(con.strong_links for con in self.index.values() if not con.solved)

        for link in all_links:
            if link.diagonal:
                continue
            s1, s2 = link.get_cells()
            s_links[link.link].add(s1)
            s_links[link.link].add(s2)

        for sk in Skyscraper(s_links):
            self.evaluate_result(sk)
            if not isinstance(sk, NoOp):
                sk: Excluded
                set_log(
                    msg=set_result(sk),
                    fn="skyscraper",
                )
                result = True

        return result

    @cleanup
    def two_string_kite(self) -> bool:
        result: bool = False
        self._get_all_bival_cells()

        s_links: dict[int, set[StrongLink]] = defaultdict(set)

        all_links: Iterable[StrongLink] = mi.flatten(con.strong_links for con in self.index.values() if not con.solved)

        for link in all_links:
            if link.diagonal:
                continue
            s1, s2 = link.get_cells()
            s_links[link.link].add(s1)
            s_links[link.link].add(s2)

        for tsk in TwoStringKite(s_links):
            self.evaluate_result(tsk)
            if not isinstance(tsk, NoOp):
                tsk: Excluded
                set_log(
                    msg=set_result(tsk),
                    fn="two_string_kite",
                )
                result = True

        return result
