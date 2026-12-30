import json
import time
from pathlib import Path

import click

from pydoku.solver import Solver

from ...utils import EmptyCellError, IllegalAnswerError, MultipleSolutionError
from ...utils.logger import logger
from ..solve.solve import Level, LogLevel

PUZZLES: str = "./tests/data/puzzles.json"
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.command("run-all", short_help="executes multple puzzles", context_settings=CONTEXT_SETTINGS)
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
    "-c",
    "--rounds",
    type=click.INT,
    default=5,
    help="Max number of rounds to run.",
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
    help="Log level.",
)
@click.option(
    "--view",
    type=click.BOOL,
    is_flag=True,
    default=False,
    help="View the completed puzzle.",
)
@click.option(
    "--stats",
    type=click.BOOL,
    is_flag=True,
    default=False,
    help="View completion stats.",
)
@click.option(
    "--timer",
    type=click.BOOL,
    is_flag=True,
    default=False,
    help="View total execution time.",
)
def run_all(
    filepath: Path,
    level: str,
    verify: bool,
    range: int,
    rounds: int,
    start: int,
    loglevel: LogLevel = LogLevel.WARNING,
    view: bool = False,
    stats: bool = False,
    timer: bool = False,
) -> None:
    """

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605
    logger.setLevel(loglevel.upper())

    stats_dict: dict[str, int] = {"solved": 0, "unsolved": 0, "failed": 0}
    now = time.time()
    puzzles = open_file(filename=filepath, level=level)
    if range == -1:
        range = 101

    if start and range:
        range += start

    p = [puzzles.get(i) for i in list(puzzles.keys())[start:range]]

    for i, k in enumerate(p, start + 1):
        solver: Solver = Solver.run_all(k)
        board = solver.board

        try:
            solver.solve(rounds=rounds)
            if board.verify() is True:
                stats_dict["solved"] += 1
            if board.verify() is False:
                stats_dict["unsolved"] += 1
        except (MultipleSolutionError, IllegalAnswerError, EmptyCellError) as e:
            stats_dict["failed"] += 1
            if view:
                print(f"{i:02d}: Failed - {e}")
            continue

        if view:
            if verify:
                print(f"{i:02d}: {board.show(verify=False, print_verify=verify)}")
            else:
                print(f"{i:02d}: {board.verify()}")

    end = time.time()
    if stats:
        total: int = sum(stats_dict.values())
        success: float = stats_dict.get("solved") / total
        print()
        print(f"Total puzzles: {total}")
        print()
        print(f"Successful solves: {stats_dict.get('solved')}")
        print(f"Unsuccessful solves: {stats_dict.get('unsolved')}")
        if stats_dict.get("failed"):
            print(f"Failures: {stats_dict.get('failed')}")
        print()
        print(f"Success rate: {success * 100:.02f}%")

    if timer:
        print(f"Solve time: {end - now:.02f} seconds.")


def open_file(filename: Path, level: Level) -> dict[int, list[list[int]]]:
    with open(filename, "r") as fh:
        puzzles: dict[str, list[list[int]]] = json.load(fh)

    if level not in puzzles:
        raise KeyError(f"Level `{level}` not found.")

    return puzzles.get(level)
