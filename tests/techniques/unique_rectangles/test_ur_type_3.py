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


@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(7 in board.houses[7][i] for i in [4, 7])
    assert all(9 in board.houses[7][i] for i in [4, 7])
    assert all(7 in board.houses[8][i] for i in [6, 9])
    assert all(9 in board.houses[8][i] for i in [6, 9])

    res = board.unique_rectangle_type_3()
    assert res is True

    assert all(7 in board.houses[7][i] for i in [4, 7])
    assert all(9 in board.houses[7][i] for i in [4, 7])
    assert all(7 in board.houses[8][i] for i in [6, 9])
    assert all(9 in board.houses[8][i] for i in [6, 9])

    assert 2 not in board.columns[6][6]
    assert 5 not in board.columns[6][6]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.hidden_double()
    # House 1, 7,9
    # House 4 1,3

    assert all(5 in board.houses[1][i] for i in [7, 9])
    assert all(9 in board.houses[1][i] for i in [7, 9])
    assert all(5 in board.houses[4][i] for i in [1, 3])
    assert all(9 in board.houses[4][i] for i in [1, 3])
    assert all(6 in board.houses[4][i] for i in [1, 3])
    assert all(7 in board.houses[4][i] for i in [3])

    res = board.unique_rectangle_type_3()
    assert res is False


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.locked_candidate()
    board.hidden_double()
    board.pointing_tuple()

    assert all(1 in board.houses[1][i] for i in [2, 8])
    assert all(4 in board.houses[1][i] for i in [2, 8])
    assert all(1 in board.houses[2][i] for i in [1, 7])
    assert all(4 in board.houses[2][i] for i in [1, 7])
    assert all(2 in board.houses[8][i] for i in [1])
    assert all(4 in board.houses[8][i] for i in [1])

    res = board.unique_rectangle_type_3()
    assert res is True

    assert all(1 in board.houses[1][i] for i in [2, 8])
    assert all(4 in board.houses[1][i] for i in [2, 8])
    assert all(1 in board.houses[2][i] for i in [1, 7])
    assert all(4 in board.houses[2][i] for i in [1, 7])
    assert all(2 not in board.houses[8][i] for i in [1])
    assert all(4 in board.houses[8][i] for i in [1])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.locked_candidate()
    board.hidden_double()
    board.pointing_tuple()
    board.houses[9][5].pop(9)
    # House 8 36
    # House 9 2,5

    assert all(3 in board.houses[8][i] for i in [3, 6])
    assert all(4 in board.houses[8][i] for i in [3, 6])
    assert all(3 in board.houses[9][i] for i in [2, 5])
    assert all(4 in board.houses[9][i] for i in [2, 5])

    assert 2 not in board.columns[6][6]
    assert 5 not in board.columns[6][6]

    board.show()

    res = board.unique_rectangle_type_3()
    assert res is True

    assert all(3 in board.houses[8][i] for i in [3, 6])
    assert all(4 in board.houses[8][i] for i in [3, 6])
    assert all(3 in board.houses[9][i] for i in [2, 5])
    assert all(4 in board.houses[9][i] for i in [2, 5])

    assert all(2 not in board.columns[8][i] for i in [1, 2, 4])
    assert all(8 not in board.columns[8][i] for i in [1, 2, 4])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.locked_candidate()
    board.hidden_double()
    board.pointing_tuple()
    # House 6 7,9
    # House 9 1,3
    # Row 7 5,6 - 3,7,8

    assert all(2 in board.houses[6][i] for i in [7, 9])
    assert all(4 in board.houses[6][i] for i in [7, 9])
    assert all(2 in board.houses[9][i] for i in [1, 3])
    assert all(4 in board.houses[9][i] for i in [1, 3])

    assert all(4 in board.houses[8][i] for i in [2])

    res = board.unique_rectangle_type_3()
    assert res is True

    assert all(2 in board.houses[6][i] for i in [7, 9])
    assert all(4 in board.houses[6][i] for i in [7, 9])
    assert all(2 in board.houses[9][i] for i in [1, 3])
    assert all(4 in board.houses[9][i] for i in [1, 3])

    assert all(4 in board.houses[8][i] for i in [2])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(6, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_6(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[8][1].pop(6)
    board.houses[8][7].pop(6)
    board.houses[8][8].pop(7)
    board.houses[8][9].pop(7)

    assert all(1 in board.houses[7][i] for i in [1, 7])
    assert all(8 in board.houses[7][i] for i in [1, 7])
    assert all(1 in board.houses[8][i] for i in [1, 7])
    assert all(8 in board.houses[8][i] for i in [1, 7])

    assert all(7 in board.houses[8][i] for i in [1, 7, 2])

    res = board.unique_rectangle_type_3()
    assert res is True

    assert all(1 in board.houses[7][i] for i in [1, 7])
    assert all(8 in board.houses[7][i] for i in [1, 7])
    assert all(1 in board.houses[8][i] for i in [1, 7])
    assert all(8 in board.houses[8][i] for i in [1, 7])

    assert all(7 in board.houses[8][i] for i in [1, 7])
    assert all(7 not in board.houses[8][i] for i in [2])
