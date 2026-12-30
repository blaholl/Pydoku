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
    [(1, "skyscraper")],
    indirect=True,
)
def test_skyscraper_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.naked_double()
    board.pointing_tuple()
    board.houses[6][6].pop(1)
    print()

    assert all(1 in board.columns[9][i] for i in [6, 9])
    assert all(1 in board.columns[6][i] for i in [6, 8])
    assert 1 in board.houses[9][4]
    assert 1 in board.houses[8][8]

    res = board.skyscraper()
    assert res is True

    assert all(1 in board.columns[9][i] for i in [6, 9])
    assert all(1 in board.columns[6][i] for i in [6, 8])
    assert 1 not in board.houses[9][4]
    assert 1 not in board.houses[8][8]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "skyscraper")],
    indirect=True,
)
def test_skyscraper_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[5][8].pop(4)
    board.hidden_double()
    board.houses[8][8].pop(1)

    assert all(1 in board.columns[5][i] for i in [3, 6])
    assert all(1 in board.columns[7][i] for i in [2, 6])
    assert 1 in board.houses[2][4]
    assert 1 in board.houses[3][8]

    res = board.skyscraper()
    assert res is True

    assert all(1 in board.columns[5][i] for i in [3, 6])
    assert all(1 in board.columns[7][i] for i in [2, 6])
    assert 1 not in board.houses[2][4]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "skyscraper")],
    indirect=True,
)
def test_skyscraper_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.hidden_double()
    board.houses[6][6].pop(9)
    board.columns[9][7].pop(8)
    board.columns[9][8].pop(8)
    board.hidden_triple()
    board.pointing_tuple()
    board.houses[8][5].pop(4)

    assert all(6 in board.columns[3][i] for i in [6, 7])
    assert all(6 in board.columns[9][i] for i in [7])
    assert all(6 in board.columns[8][i] for i in [6])
    assert 6 in board.houses[9][5]

    res = board.skyscraper()
    assert res is True

    assert all(6 in board.columns[3][i] for i in [6, 7])
    assert all(6 in board.columns[9][i] for i in [7])
    assert all(6 in board.columns[8][i] for i in [6])
    assert 6 not in board.houses[9][5]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "skyscraper")],
    indirect=True,
)
def test_skyscraper_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.hidden_double()
    board.hidden_triple()
    board.pointing_tuple()

    assert all(2 in board.rows[2][i] for i in [4, 9])
    assert all(2 in board.columns[9][i] for i in [9])
    assert all(2 in board.columns[8][i] for i in [4])
    assert 2 in board.houses[9][5]

    res = board.skyscraper()
    assert res is True

    assert all(2 in board.rows[2][i] for i in [4, 9])
    assert all(2 in board.columns[9][i] for i in [9])
    assert all(2 in board.columns[8][i] for i in [4])
    assert 2 not in board.houses[9][5]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "skyscraper")],
    indirect=True,
)
def test_skyscraper_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.locked_candidate()

    assert all(5 in board.rows[8][i] for i in [2, 8])
    assert all(5 in board.rows[6][i] for i in [8])
    assert all(5 in board.rows[4][i] for i in [2])
    assert 5 in board.houses[4][7]

    res = board.skyscraper()
    assert res is True

    assert all(5 in board.rows[8][i] for i in [2, 8])
    assert all(5 in board.rows[6][i] for i in [8])
    assert all(5 in board.rows[4][i] for i in [2])
    assert 5 not in board.houses[4][7]
