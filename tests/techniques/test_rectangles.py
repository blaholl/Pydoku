from collections.abc import Iterable
from pathlib import Path

import pytest

from pydoku.objects import Board


@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/test-puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


def unset(board: Board, cell: Iterable[int]) -> None:
    for c in cell:
        board.index.get(c).initial = False


# @pytest.mark.skip("Not implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "avoidable_rectangle")],
    indirect=True,
)
def test_avoidable_rectangle_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    unset(board, [7, 8, board.houses[6][4].idx])
    assert board.houses[3][1].initial is False
    assert board.houses[3][2].initial is False

    assert 4 in board.houses[6][5]

    res = board.check_avoidable_rectangle()
    assert res is True

    assert 4 not in board.houses[6][5]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "avoidable_rectangle")],
    indirect=True,
)
def test_avoidable_rectangle_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    unset(board, [33, 47, 51])

    assert 4 in board.houses[4][2]

    res = board.check_avoidable_rectangle()
    assert res is True

    assert 4 not in board.houses[4][2]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "avoidable_rectangle")],
    indirect=True,
)
def test_avoidable_rectangle_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    unset(board, [board.houses[3][4].idx, board.houses[3][6].idx, board.houses[9][6].idx])

    assert 3 in board.houses[9][4]

    res = board.check_avoidable_rectangle()
    assert res is True

    assert 3 not in board.houses[9][4]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "avoidable_rectangle")],
    indirect=True,
)
def test_avoidable_rectangle_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    unset(board, [board.houses[6][7].idx, board.houses[9][4].idx, board.houses[9][5].idx])

    assert 3 in board.houses[6][8]

    res = board.check_avoidable_rectangle()
    assert res is True

    assert 3 not in board.houses[6][8]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "avoidable_rectangle")],
    indirect=True,
)
def test_avoidable_rectangle_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    print()

    to_unset = [
        1,
        2,
        3,
        10,
        11,
        12,
        14,
        16,
        18,
        20,
        27,
        29,
        30,
        33,
        36,
        37,
        38,
        45,
        48,
        51,
        55,
        56,
        57,
        58,
        59,
        60,
        62,
        64,
        66,
        68,
        69,
        70,
        71,
        72,
        75,
        79,
        80,
        81,
    ]
    unset(board, to_unset)

    assert 5 in board.houses[2][8]

    res = board.check_avoidable_rectangle()
    assert res is True

    assert 5 not in board.houses[2][8]
