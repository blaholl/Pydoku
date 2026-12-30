import json
import sys
from pathlib import Path

import click

from . import add_puzzle as ap

TEST_PUZZLES: str = "./tests/data/test-puzzles.json"
CONTEXT_SETTINGS = {"help_option_names": ["-h", "--help"]}


@click.command("add", short_help="add new puzzles", context_settings=CONTEXT_SETTINGS)
@click.argument(
    "filepath",
    type=click.Path(exists=True),
    default=TEST_PUZZLES,
    help=f"Path of the file to import. [Default: {TEST_PUZZLES.split('/')[-1]}]",
)
@click.option(
    "-l",
    "--level",
    type=click.STRING,
    required=False,
    help="Top-level key to which to add the puzzle. Should be snake_case.",
)
@click.option(
    "-n",
    "--new",
    type=click.STRING,
    required=False,
    help="Creates a new top-level key. Should be snake_case.",
)
@click.option(
    "-s", "--string", type=click.STRING, required=False, help="Takes an 81-character string and builds a puzzle."
)
def add(filepath: str, level: str, new: str, string: int) -> None:
    """

    \b
     _____  __   __ ______   _____  _     _ _     _
    |_____]   \_/   |     \ |     | |____/  |     |
    |          |    |_____/ |_____| |    \_ |_____|
    """  # noqa: W605
    if new:
        level = new
    if string:
        set_string_input_and_file(filepath, level, string)
        sys.exit(0)
    else:
        while True:
            set_input_and_file(filepath, level)


def set_input_and_file(filepath: str, level: str) -> None:
    all_rows: list[list[int]] = []
    for i in range(1, 10):
        row = ap.input_row(i)
        all_rows.append(row)

    puzzles = open_file(filename=filepath)
    key: str = get_key(puzzles, level)

    if not puzzles.get(level):
        puzzles[level] = {key: all_rows}
    else:
        puzzles[level][key] = all_rows

    set_file(filepath, puzzles)

    click.echo(f"Puzzle {key} added to {level}.")


def set_string_input_and_file(filepath: str, level: str, string: str) -> None:
    print(string)
    puzzle = ap.build_puzzle_from_string(string)

    puzzles = open_file(filename=filepath)
    key: str = get_key(puzzles, level)

    if not puzzles.get(level):
        puzzles[level] = {key: puzzle}
    else:
        puzzles[level][key] = puzzle

    set_file(filepath, puzzles)

    click.echo(f"Puzzle {key} added to {level}.")


def open_file(filename: Path) -> dict[int, list[list[int]]]:
    with open(filename, "r") as fh:
        puzzles = json.load(fh)

    return puzzles


def set_file(filename: Path, data: dict) -> None:
    with open(filename, "w") as fh:
        json.dump(data, fh, indent=2)


def get_key(puzzles: dict[str, list[list[int]]], level: str) -> str:
    keys = puzzles.get(level, {}).keys()
    if not keys:
        return "1"

    sorted_keys = sorted([int(i) for i in keys])
    return str(max(sorted_keys) + 1)
