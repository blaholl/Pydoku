import json

# from multiprocessing import Pool
from pathlib import Path

import click

from pydoku.solver import Solver

from ...utils.logger import logger
from ..solve.solve import Level, LogLevel

PUZZLES: str = "./tests/data/puzzles.json"
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.command("run_all", short_help="executes multple puzzles", context_settings=CONTEXT_SETTINGS)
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
    "-s",
    "--start",
    type=click.INT,
    default=0,
    help="Puzzle to start from",
)
@click.option(
    "-r",
    "--range",
    type=click.INT,
    default=-1,
    help="Specified range to only run a subset of the total number of puzzles.",
)
@click.option(
    "-t",
    "--threads",
    type=click.INT,
    help="Number of threads to use.",
)
@click.option(
    "--verify",
    is_flag=True,
    default=False,
    help="Flag to display container-level verification at end of run.",
)
@click.option(
    "--loglevel",
    type=click.Choice(LogLevel, case_sensitive=False),
    default=LogLevel.WARNING,
    help="Level of the puzzle to retrieve.",
)
def run_all(
    filepath: Path,
    level: str,
    verify: bool,
    range: int,
    start: int,
    threads: int = 1,
    loglevel: LogLevel = LogLevel.WARNING,
) -> None:
    """

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605
    logger.setLevel(loglevel.upper())
    puzzles = open_file(filename=filepath, level=level)
    if range == -1:
        range = 101

    if start and range:
        range += start

    p = [puzzles.get(i) for i in list(puzzles.keys())[start:range]]

    for k in p:
        solver: Solver = Solver.run_all(k)
        board = solver.board

        solver.solve()

        board.show(verify=False, print_verify=verify)


def open_file(filename: Path, level: Level) -> dict[int, list[list[int]]]:
    with open(filename, "r") as fh:
        puzzles: dict[str, list[list[int]]] = json.load(fh)

    if level not in puzzles:
        raise KeyError(f"Level `{level}` not found.")

    return puzzles.get(level)
