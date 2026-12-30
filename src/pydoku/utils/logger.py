"""Module containig various logging functions."""

import logging
import sys
from collections.abc import Iterable
from functools import singledispatch
from typing import TYPE_CHECKING

from .result import Excluded, Solved

if TYPE_CHECKING:
    from ..objects import Cell

logger = logging.getLogger(__name__)
logging.basicConfig(
    stream=sys.stdout,
    level=logging.DEBUG,
    format="[{generic_func}:{lineno}] - {message}",
    style="{",
)


def set_log(msg: str, level: str = logging.INFO, fn: str | None = None) -> None:
    """Function for setting log strings.

    Args:
        msg (str): Log message.
        level (str, optional): Logging level. Defaults to logging.DEBUG.
        fn (str | None, optional): Function name. Defaults to None.
    """
    if not fn:
        fn = "funcName"
    logger.log(level=level, msg=msg, extra={"generic_func": fn})


def set_excluded(nums: Iterable[int]) -> str:
    return f"{', '.join(str(i) for i in nums)}"


def set_cells(cells: Iterable[Cell]) -> str:
    return f"\n\t{'\n\t'.join(repr(c) for c in cells)}"


def set_solved(cell: Cell) -> str:
    return f"`{cell.solution}` in Cell(idx={cell.idx}, {cell.pos})"


@singledispatch
def set_result(result: Solved) -> str:
    return set_solved(result.cell)


@set_result.register(Excluded)
def _(result: Excluded) -> str:
    return f"Excluded {set_excluded(result.to_exclude)} from:{set_cells(result.cells)}"
