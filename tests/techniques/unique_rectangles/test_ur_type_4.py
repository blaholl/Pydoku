from pathlib import Path

import pytest

from pydoku.objects import Board


# @pytest.skip("Not implements", allow_module_level=True)
@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/test-puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    assert all(3 in board.rows[7][i] for i in [6, 9])
    assert all(4 in board.rows[7][i] for i in [6, 9])
    assert all(3 in board.rows[8][i] for i in [6, 9])
    assert all(4 in board.rows[8][i] for i in [6, 9])

    res = board.check_unique_rectangle_type_4()
    assert res is True

    assert all(3 in board.rows[7][i] for i in [6, 9])
    assert all(4 in board.rows[7][i] for i in [6, 9])
    assert all(3 not in board.rows[8][i] for i in [6, 9])
    assert all(4 in board.rows[8][i] for i in [6, 9])
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 6 1,4
    # House 5 2,5

    assert all(4 in board.houses[6][i] for i in [1, 4])
    assert all(7 in board.houses[6][i] for i in [1, 4])
    assert all(4 in board.houses[5][i] for i in [2, 5])
    assert all(7 in board.houses[5][i] for i in [2, 5])

    res = board.check_unique_rectangle_type_4()
    print(res)
    # assert res is True

    # assert all(4 in board.houses[6][i] for i in [1, 4])
    # assert all(7 in board.houses[6][i] for i in [1, 4])
    # assert all(4 not in board.houses[5][i] for i in [2, 5])
    # assert all(7 in board.houses[5][i] for i in [2, 5])

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()
    board.check_pointing_tuple()

    assert all(5 in board.houses[1][i] for i in [2, 3])
    assert all(9 in board.houses[1][i] for i in [2, 3])
    assert all(5 in board.houses[7][i] for i in [5, 6])
    assert all(9 in board.houses[7][i] for i in [5, 6])

    res = board.check_unique_rectangle_type_4()
    assert res is True

    assert all(5 in board.houses[1][i] for i in [2, 3])
    assert all(9 in board.houses[1][i] for i in [2, 3])
    assert all(5 not in board.houses[7][i] for i in [5, 6])
    assert all(9 in board.houses[7][i] for i in [5, 6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(1 in board.houses[1][i] for i in [1, 2])
    assert all(6 in board.houses[1][i] for i in [1, 2])
    assert all(1 in board.houses[7][i] for i in [1, 2])
    assert all(6 in board.houses[7][i] for i in [1, 2])

    res = board.check_unique_rectangle_type_4()
    assert res is True

    assert all(1 in board.houses[1][i] for i in [1, 2])
    assert all(6 in board.houses[1][i] for i in [1, 2])
    assert all(1 not in board.houses[7][i] for i in [1, 2])
    assert all(6 in board.houses[7][i] for i in [1, 2])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()
    board.houses[4][3].pop(8)
    board.check_pointing_tuple()

    assert all(6 in board.houses[5][i] for i in [1, 7])
    assert all(8 in board.houses[5][i] for i in [1, 7])
    assert all(6 in board.houses[4][i] for i in [1, 7])
    assert all(8 in board.houses[4][i] for i in [1, 7])

    res = board.check_unique_rectangle_type_4()
    assert res is True

    assert all(6 in board.houses[5][i] for i in [1, 7])
    assert all(8 in board.houses[5][i] for i in [1, 7])
    assert all(6 not in board.houses[4][i] for i in [1, 7])
    assert all(8 in board.houses[4][i] for i in [1, 7])
