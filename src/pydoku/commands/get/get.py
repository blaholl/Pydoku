import logging
from pathlib import Path

import click

from pydoku.solver import Solver

from ...utils.logger import logger
from ..solve.solve import Level

PUZZLES: str = "./tests/data/puzzles.json"
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.command("get", short_help="retrieve a single puzzle for inspection", context_settings=CONTEXT_SETTINGS)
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
def get(filepath: Path, level: str, puzzle: int, populate: bool) -> None:
    """

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605
    logger.setLevel(logging.WARNING)

    solver: Solver = Solver.open(filepath, level, puzzle, populate=populate)
    board = solver.board

    board.show()
