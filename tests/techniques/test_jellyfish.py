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
    [(1, "jellyfish")],
    indirect=True,
)
def test_jellyfish_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()
    board.check_pointing_tuple()
    board.houses[7][5].pop(3)
    board.houses[3][1].pop([2, 4])
    board.houses[3][3].pop(3)
    board.houses[3][5].pop([3, 7])
    board.houses[3][6].pop([4, 5])
    board.houses[9][5].pop(3)

    assert all(4 in board.rows[3][i] for i in [4, 7, 8])
    assert all(4 in board.rows[5][i] for i in [4, 7, 8])
    assert all(4 in board.rows[7][i] for i in [2, 8])
    assert all(4 in board.rows[8][i] for i in [2, 4, 7, 8])

    assert all(4 in board.rows[1][i] for i in [3, 5, 9])
    assert all(4 in board.rows[2][i] for i in [3, 6, 8])
    assert all(4 in board.rows[4][i] for i in [5, 6, 9])
    assert all(4 in board.rows[9][i] for i in [4, 5, 7, 8, 9])

    res = board.check_jellyfish()
    assert res is True

    assert all(4 in board.rows[3][i] for i in [4, 7, 8])
    assert all(4 in board.rows[5][i] for i in [4, 7, 8])
    assert all(4 in board.rows[7][i] for i in [2, 8])
    assert all(4 in board.rows[8][i] for i in [2, 4, 7, 8])

    assert all(4 in board.rows[1][i] for i in [3, 5, 9])
    assert all(4 in board.rows[2][i] for i in [3, 6])
    assert all(4 in board.rows[4][i] for i in [5, 6, 9])
    assert all(4 in board.rows[9][i] for i in [5, 9])

    assert all(4 not in board.rows[1][i] for i in [2, 4, 7, 8])
    assert all(4 not in board.rows[2][i] for i in [2, 5, 7, 8])
    assert all(4 not in board.rows[4][i] for i in [2, 4, 7, 8])
    assert all(4 not in board.rows[9][i] for i in [2, 4, 7, 8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "jellyfish")],
    indirect=True,
)
def test_jellyfish_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    assert all(2 in board.columns[1][i] for i in [4, 8])
    assert all(2 in board.columns[2][i] for i in [1, 4, 6])
    assert all(2 in board.columns[5][i] for i in [1, 4, 6, 8])
    assert all(2 in board.columns[6][i] for i in [1, 8])

    assert all(2 in board.columns[3][i] for i in [2, 6, 9])
    assert all(2 in board.columns[4][i] for i in [3, 6, 9])
    assert all(2 in board.columns[8][i] for i in [2, 3])

    res = board.check_jellyfish()
    assert res is True

    assert all(2 in board.columns[1][i] for i in [4, 8])
    assert all(2 in board.columns[2][i] for i in [1, 4, 6])
    assert all(2 in board.columns[5][i] for i in [1, 4, 6, 8])
    assert all(2 in board.columns[6][i] for i in [1, 8])

    assert all(2 in board.columns[3][i] for i in [2, 9])
    assert all(2 in board.columns[4][i] for i in [3, 9])
    assert all(2 in board.columns[8][i] for i in [2, 3])

    assert all(2 not in board.columns[3][i] for i in [6])
    assert all(2 not in board.columns[4][i] for i in [6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "jellyfish")],
    indirect=True,
)
def test_jellyfish_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    assert all(8 in board.columns[2][i] for i in [2, 3, 6, 8])
    assert all(8 in board.columns[3][i] for i in [2, 8])
    assert all(8 in board.columns[5][i] for i in [2, 3, 6])
    assert all(8 in board.columns[7][i] for i in [2, 3, 6])

    assert all(8 in board.columns[1][i] for i in [1, 2, 3, 5, 6])
    assert all(8 in board.columns[6][i] for i in [1, 4, 5])
    assert all(8 in board.columns[8][i] for i in [2, 4, 7])
    assert all(8 in board.columns[9][i] for i in [1, 5, 7])

    res = board.check_jellyfish()
    assert res is True

    assert all(8 in board.columns[2][i] for i in [2, 3, 6, 8])
    assert all(8 in board.columns[3][i] for i in [2, 8])
    assert all(8 in board.columns[5][i] for i in [2, 3, 6])
    assert all(8 in board.columns[7][i] for i in [2, 3, 6])

    assert all(8 in board.columns[1][i] for i in [1, 5])
    assert all(8 in board.columns[6][i] for i in [1, 4, 5])
    assert all(8 in board.columns[8][i] for i in [4, 7])
    assert all(8 in board.columns[9][i] for i in [1, 5, 7])

    assert all(8 not in board.columns[1][i] for i in [2, 3, 6])
    assert all(8 not in board.columns[8][i] for i in [2])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "jellyfish")],
    indirect=True,
)
def test_jellyfish_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_hidden_triple()

    assert all(5 in board.rows[1][i] for i in [3, 5, 6])
    assert all(5 in board.rows[4][i] for i in [3, 5])
    assert all(5 in board.rows[6][i] for i in [1, 3, 5, 6])
    assert all(5 in board.rows[7][i] for i in [1, 5, 6])

    assert all(5 in board.rows[2][i] for i in [2, 4, 6])
    assert all(5 in board.rows[8][i] for i in [1, 2, 7])
    assert all(5 in board.rows[9][i] for i in [4, 5, 7])

    res = board.check_jellyfish()
    assert res is True

    assert all(5 in board.rows[1][i] for i in [3, 5, 6])
    assert all(5 in board.rows[4][i] for i in [3, 5])
    assert all(5 in board.rows[6][i] for i in [1, 3, 5, 6])
    assert all(5 in board.rows[7][i] for i in [1, 5, 6])

    assert all(5 in board.rows[2][i] for i in [2, 4])
    assert all(5 in board.rows[8][i] for i in [2, 7])
    assert all(5 in board.rows[9][i] for i in [4, 7])

    assert all(5 not in board.rows[2][i] for i in [1, 3, 5, 6])
    assert all(5 not in board.rows[8][i] for i in [1, 3, 5, 6])
    assert all(5 not in board.rows[9][i] for i in [1, 3, 5, 6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "jellyfish")],
    indirect=True,
)
def test_jellyfish_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    assert all(5 in board.rows[1][i] for i in [1, 6, 9])
    assert all(5 in board.rows[4][i] for i in [6, 8])
    assert all(5 in board.rows[5][i] for i in [1, 6, 9])
    assert all(5 in board.rows[7][i] for i in [8, 9])

    assert all(5 in board.rows[2][i] for i in [1, 2, 3, 5, 7, 8])
    assert all(5 in board.rows[3][i] for i in [1, 2, 5, 7])
    assert all(5 in board.rows[6][i] for i in [1, 2, 5, 7])
    assert all(5 in board.rows[8][i] for i in [2, 3])

    res = board.check_jellyfish()
    assert res is True

    assert all(5 in board.rows[1][i] for i in [1, 6, 9])
    assert all(5 in board.rows[4][i] for i in [6, 8])
    assert all(5 in board.rows[5][i] for i in [1, 6, 9])
    assert all(5 in board.rows[7][i] for i in [8, 9])

    assert all(5 in board.rows[2][i] for i in [2, 3, 5, 7])
    assert all(5 in board.rows[3][i] for i in [2, 5, 7])
    assert all(5 in board.rows[6][i] for i in [2, 5, 7])
    assert all(5 in board.rows[8][i] for i in [2, 3])

    assert all(5 not in board.rows[2][i] for i in [1, 8])
    assert all(5 not in board.rows[3][i] for i in [1])
    assert all(5 not in board.rows[6][i] for i in [1])
