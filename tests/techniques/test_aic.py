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
    [(1, "two_string_kite")],
    indirect=True,
)
def test_two_string_kite_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(2 in board.columns[2][i] for i in [1, 8])
    assert all(2 in board.rows[3][i] for i in [3, 5])
    assert 2 in board.houses[8][5]

    res = board.two_string_kite()
    assert res is True

    assert all(2 in board.columns[2][i] for i in [1, 8])
    assert all(2 in board.rows[3][i] for i in [3, 5])
    assert 2 not in board.houses[8][5]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "two_string_kite")],
    indirect=True,
)
def test_two_string_kite_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(5 in board.columns[2][i] for i in [2, 7])
    assert all(5 in board.rows[3][i] for i in [1, 6])
    assert 5 in board.houses[8][3]

    res = board.two_string_kite()
    assert res is True

    assert all(5 in board.columns[2][i] for i in [2, 7])
    assert all(5 in board.rows[3][i] for i in [1, 6])
    assert 5 not in board.houses[8][3]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "two_string_kite")],
    indirect=True,
)
def test_two_string_kite_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.rows[5][5].pop(6)
    board.columns[7][4].pop(6)
    assert all(6 in board.columns[7][i] for i in [3, 6])
    assert all(6 in board.rows[5][i] for i in [1, 9])
    assert 6 in board.houses[1][7]

    res = board.two_string_kite()
    assert res is True

    assert all(6 in board.columns[7][i] for i in [3, 6])
    assert all(6 in board.rows[5][i] for i in [1, 9])
    assert 6 not in board.houses[1][7]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "two_string_kite")],
    indirect=True,
)
def test_two_string_kite_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.rows[6][6].pop(7)
    assert all(7 in board.columns[7][i] for i in [4, 7])
    assert all(7 in board.rows[6][i] for i in [1, 9])
    assert 7 in board.houses[7][1]

    res = board.two_string_kite()
    assert res is True

    assert all(7 in board.columns[7][i] for i in [4, 7])
    assert all(7 in board.rows[6][i] for i in [1, 9])
    assert 7 not in board.houses[7][1]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "two_string_kite")],
    indirect=True,
)
def test_two_string_kite_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[7][4].pop([4, 5])
    board.houses[9][4].pop([4, 5])
    board.naked_double()
    assert all(6 in board.columns[1][i] for i in [3, 8])
    assert all(6 in board.rows[2][i] for i in [3, 7])
    assert 6 in board.houses[9][4]

    res = board.two_string_kite()
    assert res is True

    assert all(6 in board.columns[1][i] for i in [3, 8])
    assert all(6 in board.rows[2][i] for i in [3, 7])
    assert 6 not in board.houses[9][4]
