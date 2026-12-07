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
    [(1, "swordfish")],
    indirect=True,
)
def test_swordfish_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[1][1].pop([3, 4, 8])
    print()

    assert all(8 in board.rows[3][i] for i in [1, 3, 8])
    assert all(8 in board.rows[5][i] for i in [1, 8])
    assert all(8 in board.rows[9][i] for i in [1, 3])
    assert all(8 in board.rows[4][i] for i in [1, 3])

    res = board.check_swordfish()
    assert res is True

    assert all(8 in board.rows[3][i] for i in [1, 3, 8])
    assert all(8 in board.rows[5][i] for i in [1, 8])
    assert all(8 in board.rows[9][i] for i in [1, 3])

    assert all(8 not in board.rows[1][i] for i in [1, 3, 8])
    assert all(8 not in board.rows[2][i] for i in [1, 3, 8])
    assert all(8 not in board.rows[4][i] for i in [1, 3, 8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "swordfish")],
    indirect=True,
)
def test_swordfish_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[9][2].pop([7, 8])

    assert all(7 in board.columns[2][i] for i in [3, 7, 8])
    assert all(7 in board.columns[6][i] for i in [7, 8])
    assert all(7 in board.columns[8][i] for i in [3, 8])

    assert all(7 in board.columns[3][i] for i in [2, 3, 4, 6, 7, 9])
    assert all(7 in board.columns[7][i] for i in [6, 7, 8, 9])
    assert all(7 in board.columns[9][i] for i in [2, 3, 4, 6])

    res = board.check_swordfish()
    assert res is True

    assert all(7 in board.columns[2][i] for i in [3, 7, 8])
    assert all(7 in board.columns[6][i] for i in [7, 8])
    assert all(7 in board.columns[8][i] for i in [3, 8])

    assert all(7 in board.columns[3][i] for i in [2, 4, 6, 9])
    assert all(7 in board.columns[7][i] for i in [6, 9])
    assert all(7 in board.columns[9][i] for i in [2, 4, 6])

    assert all(7 not in board.columns[3][i] for i in [3, 7])
    assert all(7 not in board.columns[7][i] for i in [7, 8])
    assert all(7 not in board.columns[9][i] for i in [3])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "swordfish")],
    indirect=True,
)
def test_swordfish_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(3 in board.columns[3][i] for i in [6, 8])
    assert all(3 in board.columns[5][i] for i in [7, 8])
    assert all(3 in board.columns[9][i] for i in [6, 7, 8])

    assert all(3 in board.columns[1][i] for i in [4, 8, 9])
    assert all(3 in board.columns[7][i] for i in [3, 4, 9])
    assert all(3 in board.columns[8][i] for i in [3, 6, 9])

    res = board.check_swordfish()
    assert res is True

    assert all(3 in board.columns[3][i] for i in [6, 8])
    assert all(3 in board.columns[5][i] for i in [7, 8])
    assert all(3 in board.columns[9][i] for i in [6, 7, 8])

    assert all(3 in board.columns[1][i] for i in [4, 9])
    assert all(3 in board.columns[7][i] for i in [3, 4, 9])
    assert all(3 in board.columns[8][i] for i in [3, 9])

    assert all(3 not in board.columns[1][i] for i in [6, 7, 8])
    assert all(3 not in board.columns[7][i] for i in [6, 7, 8])
    assert all(3 not in board.columns[8][i] for i in [6, 7, 8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "swordfish")],
    indirect=True,
)
def test_swordfish_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_hidden_double()
    board.check_pointing_tuple()
    board.check_locked_candidate()
    board.houses[4][7].pop(3)

    assert all(3 in board.rows[1][i] for i in [3, 7])
    assert all(3 in board.rows[4][i] for i in [3, 4])
    assert all(3 in board.rows[6][i] for i in [3, 4, 7])

    assert all(3 in board.rows[2][i] for i in [1, 7, 9])
    assert all(3 in board.rows[5][i] for i in [1, 3, 4, 8])
    assert all(3 in board.rows[7][i] for i in [8, 9])

    res = board.check_swordfish()
    assert res is True

    assert all(3 in board.rows[1][i] for i in [3, 7])
    assert all(3 in board.rows[4][i] for i in [3, 4])
    assert all(3 in board.rows[6][i] for i in [3, 4, 7])

    assert all(3 in board.rows[2][i] for i in [1, 9])
    assert all(3 in board.rows[5][i] for i in [1, 8])
    assert all(3 in board.rows[7][i] for i in [8, 9])

    assert all(3 not in board.rows[2][i] for i in [7])
    assert all(3 not in board.rows[5][i] for i in [3, 4])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "swordfish")],
    indirect=True,
)
def test_swordfish_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.rows[1][4].pop(7)
    board.rows[2][5].pop(7)
    board.rows[9][1].pop(7)

    assert all(7 in board.rows[1][i] for i in [2, 7])
    assert all(7 in board.rows[2][i] for i in [4, 7])
    assert all(7 in board.rows[9][i] for i in [2, 4])

    assert all(7 in board.rows[3][i] for i in [1, 3, 4, 5])
    assert all(7 in board.rows[6][i] for i in [1, 3])
    assert all(7 in board.rows[7][i] for i in [2, 3, 5])

    res = board.check_swordfish()
    assert res is True

    assert all(7 in board.rows[1][i] for i in [2, 7])
    assert all(7 in board.rows[2][i] for i in [4, 7])
    assert all(7 in board.rows[9][i] for i in [2, 4])

    assert all(7 in board.rows[3][i] for i in [1, 5])
    assert all(7 in board.rows[6][i] for i in [1])
    assert all(7 in board.rows[7][i] for i in [1, 5])

    assert all(7 not in board.rows[3][i] for i in [2, 4, 7])
    assert all(7 not in board.rows[6][i] for i in [2, 4, 7])
    assert all(7 not in board.rows[7][i] for i in [2, 4, 7])
