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
    [(1, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(5 in board.houses[9][i] for i in [5, 6])
    assert all(8 in board.houses[9][i] for i in [5, 6])

    assert all(2 in board.houses[6][i] for i in [7, 8, 9])
    assert all(5 in board.houses[6][i] for i in [8, 9])
    assert all(8 in board.houses[6][i] for i in [7, 8, 9])

    res = board.check_unique_rectangle_type_2()
    assert res is True

    assert all(5 in board.houses[9][i] for i in [5, 6])
    assert all(8 in board.houses[9][i] for i in [5, 6])
    assert all(2 in board.houses[6][i] for i in [8, 9])
    assert all(2 not in board.houses[6][i] for i in [7])

    assert all(5 in board.houses[6][i] for i in [8, 9])
    assert all(8 in board.houses[6][i] for i in [7, 8, 9])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 4 4,7
    # House 7 3,4,7
    board.houses[7][2].pop(8)
    board.check_naked_double()
    assert all(4 in board.houses[4][i] for i in [8, 9])
    assert all(7 in board.houses[4][i] for i in [8, 9])

    assert all(3 in board.houses[7][i] for i in [1, 2, 3])
    assert all(4 in board.houses[7][i] for i in [2, 3])
    assert all(7 in board.houses[7][i] for i in [2, 3])

    res = board.check_unique_rectangle_type_2()
    assert res is True

    assert all(4 in board.houses[4][i] for i in [8, 9])
    assert all(7 in board.houses[4][i] for i in [8, 9])

    assert all(3 in board.houses[7][i] for i in [2, 3])
    assert all(3 not in board.houses[7][i] for i in [1])
    assert all(4 in board.houses[7][i] for i in [2, 3])
    assert all(7 in board.houses[7][i] for i in [2, 3])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 1 1,8
    # House 3 1,2,8
    board.check_hidden_double()
    board.houses[3][1].pop(7)

    assert all(1 in board.houses[1][i] for i in [2, 5])
    assert all(8 in board.houses[1][i] for i in [2, 5])

    assert all(2 in board.houses[3][i] for i in [1, 3, 4, 6])
    assert all(2 in board.columns[7][i] for i in [1, 2, 7, 9])
    assert all(1 in board.houses[3][i] for i in [1, 4])
    assert all(8 in board.houses[3][i] for i in [1, 4])

    res = board.check_unique_rectangle_type_2()
    assert res is True

    assert all(1 in board.houses[1][i] for i in [2, 5])
    assert all(8 in board.houses[1][i] for i in [2, 5])

    assert all(2 in board.houses[3][i] for i in [1, 4])
    assert all(2 not in board.houses[3][i] for i in [3, 6])
    assert all(2 in board.columns[7][i] for i in [1, 2])
    assert all(2 not in board.columns[7][i] for i in [7, 9])
    assert all(1 in board.houses[3][i] for i in [1, 4])
    assert all(8 in board.houses[3][i] for i in [1, 4])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    assert all(6 in board.houses[2][i] for i in [1, 2])
    assert all(9 in board.houses[2][i] for i in [1, 2])

    assert all(2 in board.houses[5][i] for i in [7, 8, 9])
    assert all(6 in board.houses[5][i] for i in [7, 8])
    assert all(9 in board.houses[5][i] for i in [7, 8])

    res = board.check_unique_rectangle_type_2()
    assert res is True

    assert all(6 in board.houses[2][i] for i in [1, 2])
    assert all(9 in board.houses[2][i] for i in [1, 2])

    assert all(2 in board.houses[5][i] for i in [7, 8])
    assert all(2 not in board.houses[5][i] for i in [9])
    assert all(6 in board.houses[5][i] for i in [7, 8])
    assert all(9 in board.houses[5][i] for i in [7, 8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 3 4,2
    # House 1 2,4,5
    board.check_hidden_double()

    assert all(4 in board.houses[3][i] for i in [4, 7])
    assert all(2 in board.houses[3][i] for i in [4, 7])

    assert all(2 in board.houses[1][i] for i in [4, 7])
    assert all(4 in board.houses[1][i] for i in [4, 7])
    assert all(5 in board.columns[1][i] for i in [2, 3, 4])
    assert all(5 in board.columns[2][i] for i in [2, 3])

    res = board.check_unique_rectangle_type_2()
    assert res is True

    assert all(4 in board.houses[3][i] for i in [4, 7])
    assert all(2 in board.houses[3][i] for i in [4, 7])

    assert all(2 in board.houses[1][i] for i in [4, 7])
    assert all(4 in board.houses[1][i] for i in [4, 7])
    assert all(5 in board.columns[1][i] for i in [2, 3])
    assert all(5 not in board.columns[1][i] for i in [4])
    assert all(5 not in board.columns[2][i] for i in [2, 3])
