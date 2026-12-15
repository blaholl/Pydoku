from pathlib import Path

import pytest

from pydoku.objects import Board


# @pytest.skip("Not implemented", allow_module_level=True)
@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/test-puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "ur_type_5")],
    indirect=True,
)
def test_ur_type_5_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.naked_double()
    board.pointing_tuple()
    board.locked_candidate()
    board.hidden_double()
    board.houses[4][2].pop([8])

    assert all(2 in board.houses[4][i] for i in [2, 8])
    assert all(3 in board.houses[4][i] for i in [2, 8])
    assert all(2 in board.houses[5][i] for i in [3, 9])
    assert all(3 in board.houses[5][i] for i in [3, 9])
    assert all(8 in board.houses[5][i] for i in [3, 7, 8, 9])
    assert all(8 in board.houses[4][i] for i in [8])

    res = board.unique_rectangle_type_5()
    assert res is True

    assert all(2 in board.houses[4][i] for i in [2, 8])
    assert all(3 in board.houses[4][i] for i in [2, 8])
    assert all(2 in board.houses[5][i] for i in [3, 9])
    assert all(3 in board.houses[5][i] for i in [3, 9])
    assert all(8 in board.houses[5][i] for i in [3, 9])
    assert all(8 in board.houses[4][i] for i in [8])

    assert all(8 not in board.houses[5][i] for i in [7, 8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_5")],
    indirect=True,
)
def test_ur_type_5_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 7 1,4 - exclude 1 from 6
    # House 9, 3,6
    board.naked_double()
    board.pointing_tuple()
    board.locked_candidate()
    board.hidden_double()
    board.houses[9][3].pop([1, 5])
    board.houses[9][6].pop([5])

    assert all(4 in board.houses[7][i] for i in [1, 4])
    assert all(9 in board.houses[7][i] for i in [1, 4])
    assert all(4 in board.houses[9][i] for i in [3, 6])
    assert all(9 in board.houses[9][i] for i in [3, 6])
    assert all(1 in board.houses[7][i] for i in [1, 4])
    assert all(1 in board.houses[9][i] for i in [6])

    res = board.unique_rectangle_type_5()
    assert res is True

    assert all(4 in board.houses[7][i] for i in [1, 4])
    assert all(9 in board.houses[7][i] for i in [1, 4])
    assert all(4 in board.houses[9][i] for i in [3, 6])
    assert all(9 in board.houses[9][i] for i in [3, 6])
    assert all(1 in board.houses[7][i] for i in [1, 4])
    assert all(1 in board.houses[9][i] for i in [6])

    assert all(1 not in board.houses[7][i] for i in [6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_5")],
    indirect=True,
)
def test_ur_type_5_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 7 1,3 - exclude 1 from 7
    # House 4, 1,3
    board.houses[7][3].pop([1])
    assert all(2 in board.houses[4][i] for i in [1, 3])
    assert all(5 in board.houses[4][i] for i in [1, 3])
    assert all(2 in board.houses[7][i] for i in [1, 3])
    assert all(5 in board.houses[7][i] for i in [1, 3])
    assert all(1 in board.houses[4][i] for i in [1, 3])
    assert all(1 in board.houses[7][i] for i in [1])
    assert all(1 in board.houses[4][i] for i in [7])

    res = board.unique_rectangle_type_5()
    assert res is True

    assert all(2 in board.houses[4][i] for i in [1, 3])
    assert all(5 in board.houses[4][i] for i in [1, 3])
    assert all(2 in board.houses[7][i] for i in [1, 3])
    assert all(5 in board.houses[7][i] for i in [1, 3])
    assert all(1 in board.houses[4][i] for i in [1, 3])
    assert all(1 in board.houses[7][i] for i in [1])
    assert all(1 not in board.houses[4][i] for i in [7])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_5")],
    indirect=True,
)
def test_ur_type_5_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 1 1,7 - exclude 3 from 2,3
    # House 2, 3,9
    board.naked_double()
    board.pointing_tuple()
    board.locked_candidate()
    board.hidden_double()
    board.houses[2][3].pop([1])
    board.houses[2][9].pop([1, 3])
    assert all(2 in board.houses[1][i] for i in [1, 7])
    assert all(5 in board.houses[1][i] for i in [1, 7])
    assert all(2 in board.houses[2][i] for i in [3, 9])
    assert all(5 in board.houses[2][i] for i in [3, 9])
    assert all(3 in board.houses[1][i] for i in [1, 7])
    assert all(3 in board.houses[2][i] for i in [3])

    res = board.unique_rectangle_type_5()
    assert res is True

    assert all(2 in board.houses[1][i] for i in [1, 7])
    assert all(5 in board.houses[1][i] for i in [1, 7])
    assert all(2 in board.houses[2][i] for i in [3, 9])
    assert all(5 in board.houses[2][i] for i in [3, 9])
    assert all(3 in board.houses[1][i] for i in [1, 7])
    assert all(3 in board.houses[2][i] for i in [3])

    assert all(3 not in board.houses[1][i] for i in [2, 3])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_5")],
    indirect=True,
)
def test_ur_type_5_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 7 8,9 - exclude 3 from 5
    # House 4, 8,9
    board.naked_double()
    board.pointing_tuple()
    board.locked_candidate()
    board.hidden_double()
    board.houses[4][9].pop([3, 4])
    board.houses[4][7].pop([7])

    assert all(1 in board.houses[4][i] for i in [8, 9])
    assert all(7 in board.houses[4][i] for i in [8, 9])
    assert all(1 in board.houses[7][i] for i in [8, 9])
    assert all(7 in board.houses[7][i] for i in [8, 9])
    assert all(3 in board.houses[7][i] for i in [8, 9])
    assert all(3 in board.houses[4][i] for i in [8])

    res = board.unique_rectangle_type_5()
    assert res is True

    assert all(1 in board.houses[4][i] for i in [8, 9])
    assert all(7 in board.houses[4][i] for i in [8, 9])
    assert all(1 in board.houses[7][i] for i in [8, 9])
    assert all(7 in board.houses[7][i] for i in [8, 9])
    assert all(3 in board.houses[7][i] for i in [8, 9])
    assert all(3 in board.houses[4][i] for i in [8])

    assert all(3 not in board.houses[7][i] for i in [5])
