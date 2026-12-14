"""Small set of utility functions shared across the various Unique Rectangle techniques."""

from typing import TYPE_CHECKING

from ...objects.containers import Orient

if TYPE_CHECKING:
    from ...objects import Cell, Column, Row


def get_sl(cell: Cell, orientation: Orient, open_cells: bool = False) -> list[Cell]:
    """Retrieves the partial :class:`Sightline` of a :class:`Cell` based on the orientation.

    Args:
        cell (Cell): :class:`Cell` for which to retrieve the partial :class:`Sightline`.
        orientation (Orient): If the :class:`Chute` runs along :class:`Row`-wise or :class:`Column`-wise.
        open_cells (bool, optional): If only open cells should be returned. Defaults to False.

    Returns:
        list[Cell]: Cells in the specified :class:`Container`.
    """
    match orientation:
        case Orient.ROW:
            sl: Row = cell.sightline.row
        case Orient.COLUMN:
            sl: Column = cell.sightline.col

    return sl.open if open_cells else sl


def get_orientation(c1: Cell, c2: Cell) -> Orient | None:
    if c1.shares_row(c2):
        return Orient.ROW
    elif c1.shares_col(c2):
        return Orient.COLUMN
    return
