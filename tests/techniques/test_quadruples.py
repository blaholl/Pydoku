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
    [(1, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    house = board.houses[9]

    assert all(6 in house[i] for i in [4, 7, 9])
    assert 7 in house[4]
    assert all(8 in house[i] for i in [7, 9])

    res = board.check_naked_quadruple()
    assert res is True

    assert all(6 not in house[i] for i in [4, 7, 9])
    assert 7 not in house[4]
    assert all(8 not in house[i] for i in [7, 9])

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    board.houses[3][5].pop(2)
    board.houses[6][5].pop([6, 9])
    board.houses[7][4].pop(2)
    board.houses[7][5].pop(2)
    board.houses[8][4].pop([1, 4])
    board.houses[8][6].pop(3)
    board.houses[8][9].pop(3)
    board.houses[9][5].pop([2, 3])
    board.houses[9][8].pop(3)

    row = board.rows[8]

    assert all(4 in row[i] for i in [3, 7])
    assert all(5 in row[i] for i in [2, 3, 7])
    assert 8 in row[5]

    res = board.check_naked_quadruple()
    assert res is True

    assert all(4 not in row[i] for i in [3, 7])
    assert all(5 not in row[i] for i in [2, 3, 7])
    assert 8 not in row[5]

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    row = board.rows[2]
    row[6].pop([1, 7])
    row[4].pop(1)
    row[7].pop(7)

    assert all(i in row[3] for i in [4, 6, 9])
    assert 8 in row[7]
    assert 8 in row[9]

    res = board.check_naked_quadruple()
    assert res is True

    assert all(i not in row[3] for i in [4, 6, 9])
    assert 8 not in row[7]
    assert 8 not in row[9]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    row = board.rows[1]
    row[7].pop([6, 9])

    assert all(5 in row[i] for i in [4, 5, 8, 9])
    assert all(3 in row[i] for i in [4, 5])
    assert 7 in row[9]

    res = board.check_naked_quadruple()
    assert res is True

    assert all(5 not in row[i] for i in [4, 5, 8, 9])
    assert all(3 not in row[i] for i in [4, 5])
    assert 7 not in row[9]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    house = board.houses[5]

    assert all(2 in house[i] for i in [4, 7])
    assert all(3 in house[i] for i in [1, 4])

    res = board.check_naked_quadruple()
    assert res is True

    assert all(2 not in house[i] for i in [4, 7])
    assert all(3 not in house[i] for i in [1, 4])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    col = board.columns[5]
    col[1].pop([2, 6, 9])
    col[2].pop([2, 6])
    col[3].pop(6)
    col[4].pop(2)
    col[5].pop([2, 6])
    col[6].pop([2, 5])
    col[8].pop([5, 6, 8])

    assert 2 in col[9]
    assert 3 in col[4]
    assert 1 in col[5]

    res = board.check_hidden_quadruple()
    assert res is True

    assert 2 not in col[9]
    assert 3 not in col[4]
    assert 1 not in col[5]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    house = board.houses[5]
    assert all(i in house[1] for i in [5, 6, 9])
    assert all(i in house[3] for i in [2, 9])
    assert all(i in house[7] for i in [5, 6, 9])
    assert all(i in house[9] for i in [2, 9])

    res = board.check_hidden_quadruple()
    assert res is True

    assert all(i not in house[1] for i in [5, 6, 9])
    assert all(i not in house[3] for i in [2, 9])
    assert all(i not in house[7] for i in [5, 6, 9])
    assert all(i not in house[9] for i in [2, 9])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    board.check_locked_candidate()

    house = board.houses[5]
    assert all(i in house[4] for i in [2, 4, 7])
    assert all(i in house[6] for i in [1, 2, 4])
    assert 1 in house[9]

    res = board.check_hidden_quadruple()
    assert res is True

    assert all(i not in house[4] for i in [2, 4, 7])
    assert all(i not in house[6] for i in [1, 2, 4])
    assert 1 not in house[9]


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    house = board.houses[3]
    assert all(i in house[5] for i in [1, 5, 9])
    assert all(i in house[6] for i in [1])
    assert all(i in house[8] for i in [1, 5, 9])
    assert all(i in house[9] for i in [1])

    res = board.check_hidden_quadruple()
    assert res is True

    assert all(i not in house[5] for i in [1, 5, 9])
    assert all(i not in house[6] for i in [1])
    assert all(i not in house[8] for i in [1, 5, 9])
    assert all(i not in house[9] for i in [1])

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    board.check_pointing_tuple()
    board.check_hidden_triple()

    house = board.houses[3]
    assert all(i in house[1] for i in [7])
    assert all(i in house[2] for i in [2, 7])
    assert all(i in house[3] for i in [2])
    assert all(i in house[7] for i in [6, 7])

    res = board.check_hidden_quadruple()
    assert res is True

    assert all(i not in house[1] for i in [7])
    assert all(i not in house[2] for i in [2, 7])
    assert all(i not in house[3] for i in [2])
    assert all(i not in house[7] for i in [6, 7])
