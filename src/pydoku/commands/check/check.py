import logging
from pathlib import Path
from typing import TYPE_CHECKING

import click
import more_itertools as mi

from pydoku.solver import Solver

from ...utils.logger import logger
from ..solve.solve import Level

if TYPE_CHECKING:
    from ...objects import Board, Cell

PUZZLES: str = "./tests/data/puzzles.json"
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.command("check", short_help="retrieve a single puzzle for inspection", context_settings=CONTEXT_SETTINGS)
@click.argument(
    "filepath",
    type=click.Path(exists=True),
    default=PUZZLES,
    help=f"Path of the file to import. [Default: {PUZZLES.split('/')[-1]}]",
)
@click.option(
    "-l",
    "--level",
    type=click.Choice(Level, case_sensitive=False),
    help="Level of the puzzle to retrieve.",
)
@click.option(
    "-p",
    "--puzzle",
    type=click.INT,
    help="Number of the puzzle to retrieve under each level's top-level key.",
)
@click.option(
    "--populate",
    is_flag=True,
    default=False,
    help="Populate the board or leave only initial values.",
)
def check(filepath: Path, level: str, puzzle: int, populate: bool) -> None:
    """

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605
    logger.setLevel(logging.WARNING)

    solver: Solver = Solver.open(filepath, level, puzzle, populate=populate)
    board = solver.board

    show(board)


def show(board: Board) -> None:
    output: list[str] = []
    rows = board.rows

    border = "..___ ___ ___..___ ___ ___..___ ___ ___.."
    row_border = "===|===|===||" * 3
    inner = "---|---|---||" * 3

    for row in rows:
        for h in mi.divide(3, row):
            part: list[Cell] = [h for h in h]
            output.append(f"{'|'.join([' ' + str(c.solution) + ' ' if c.solved else '   ' for c in part])}")

    print(border)
    for i, o in enumerate(mi.divide(9, output), 1):
        print("||" + "||".join(o) + "||")
        if i % 3 == 0:
            print("||" + row_border)
        else:
            print("||" + inner)
