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
    [(1, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_1(get_board_from_file: Board) -> None:
    # type_1
    board: Board = get_board_from_file
    board.check_pointing_tuple()

    assert all(2 in board.houses[3][i] for i in [3, 6])
    assert all(4 in board.houses[3][i] for i in [3, 6])
    assert all(2 in board.houses[1][i] for i in [3, 6])
    assert all(4 in board.houses[1][i] for i in [3, 6])

    res = board.check_hidden_rectangle_type_1()
    assert res is True

    assert all(2 in board.houses[3][i] for i in [3, 6])
    assert all(4 in board.houses[3][i] for i in [3, 6])
    assert all(4 in board.houses[1][i] for i in [3, 6])

    assert all(2 not in board.houses[1][i] for i in [3, 6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_2(get_board_from_file: Board) -> None:
    # type_1
    board: Board = get_board_from_file
    assert all(2 in board.houses[4][i] for i in [2, 3])
    assert all(4 in board.houses[4][i] for i in [2, 3])
    assert all(2 in board.houses[1][i] for i in [5, 6])
    assert all(4 in board.houses[1][i] for i in [5, 6])

    res = board.check_hidden_rectangle_type_1()
    assert res is True

    assert all(2 in board.houses[4][i] for i in [2, 3])
    assert all(4 in board.houses[4][i] for i in [2, 3])
    assert all(4 in board.houses[1][i] for i in [5, 6])

    assert all(2 not in board.houses[1][i] for i in [5, 6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_3(get_board_from_file: Board) -> None:
    # type_2
    board: Board = get_board_from_file
    board.houses[7][3].pop([2, 5])
    board.houses[7][5].pop(6)
    board.houses[7][6].pop([5, 9])
    board.houses[7][8].pop(6)
    assert all(1 in board.houses[7][i] for i in [5, 8])
    assert all(5 in board.houses[7][i] for i in [5, 8])
    assert all(1 in board.houses[9][i] for i in [5, 8])
    assert all(5 in board.houses[9][i] for i in [5, 8])

    res = board.check_hidden_rectangle_type_2()
    assert res is True

    assert all(1 in board.houses[7][i] for i in [5, 8])
    assert all(5 in board.houses[7][i] for i in [5])
    assert all(1 in board.houses[9][i] for i in [5, 8])
    assert all(5 in board.houses[9][i] for i in [5, 8])

    assert all(5 not in board.houses[7][i] for i in [8])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_4(get_board_from_file: Board) -> None:
    # type_3
    board: Board = get_board_from_file
    board.houses[7][3].pop(5)
    board.check_locked_candidate()

    assert all(6 in board.houses[7][i] for i in [3, 6])
    assert all(9 in board.houses[7][i] for i in [3, 6])
    assert all(6 in board.houses[8][i] for i in [1, 4])
    assert all(9 in board.houses[8][i] for i in [1, 4])

    board.show()

    res = board.check_hidden_rectangle_type_3()
    assert res is True

    assert board.houses[7][3].solution == 6
    assert all(9 in board.houses[7][i] for i in [6])
    assert board.houses[8][4].solution == 6
    assert all(9 in board.houses[8][i] for i in [1])

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_5(get_board_from_file: Board) -> None:
    # Type_2
    board: Board = get_board_from_file
    assert all(5 in board.houses[4][i] for i in [4, 5])
    assert all(8 in board.houses[4][i] for i in [4, 5])
    assert all(5 in board.houses[7][i] for i in [4, 5])
    assert all(8 in board.houses[7][i] for i in [4, 5])

    res = board.check_hidden_rectangle_type_2()
    assert res is True

    assert all(5 in board.houses[4][i] for i in [5])
    assert all(8 in board.houses[4][i] for i in [4, 5])
    assert all(5 in board.houses[7][i] for i in [4, 5])
    assert all(8 in board.houses[7][i] for i in [4, 5])

    assert all(5 not in board.houses[4][i] for i in [4])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(6, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_6(get_board_from_file: Board) -> None:
    # type_4
    board: Board = get_board_from_file
    print()
    board.check_pointing_tuple()
    board.houses[5][8].pop([4, 8])
    board.houses[5][7].pop([1, 9])
    board.check_naked_double()

    assert all(1 in board.houses[4][i] for i in [1, 7])
    assert all(9 in board.houses[4][i] for i in [1, 7])
    assert all(1 in board.houses[5][i] for i in [2, 5, 8])
    assert all(9 in board.houses[5][i] for i in [2, 5, 8])

    res = board.check_hidden_rectangle_type_4()
    assert res is True

    assert board.houses[4][1] == 1
    assert all(9 in board.houses[4][i] for i in [7])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(7, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_7(get_board_from_file: Board) -> None:
    # type_3
    board: Board = get_board_from_file
    board.houses[1][9].pop(9)
    board.check_locked_candidate()

    assert all(1 in board.houses[1][i] for i in [6, 9])
    assert all(8 in board.houses[1][i] for i in [6, 9])
    assert all(1 in board.houses[2][i] for i in [4, 7])
    assert all(8 in board.houses[2][i] for i in [4, 7])

    board.show()

    res = board.check_hidden_rectangle_type_3()
    assert res is True

    assert all(1 in board.houses[1][i] for i in [6])
    assert board.houses[1][9] == 8
    assert all(1 in board.houses[2][i] for i in [7])
    assert board.houses[2][4] == 8

    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(8, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_8(get_board_from_file: Board) -> None:
    # type_4
    board: Board = get_board_from_file
    board.check_locked_candidate()
    board.check_pointing_tuple()

    board.houses[1][4].pop([2, 4])
    board.houses[1][8].pop(9)

    assert all(9 in board.houses[3][i] for i in [7, 9])
    assert all(6 in board.houses[3][i] for i in [7, 9])
    assert all(9 in board.houses[6][i] for i in [7, 9])
    assert all(6 in board.houses[6][i] for i in [7, 9])

    res = board.check_hidden_rectangle_type_4()
    assert res is True

    assert board.houses[3][9] == 9


@pytest.mark.parametrize(
    "get_board_from_file",
    [(9, "hidden_rectangle")],
    indirect=True,
)
def test_hidden_rectangle_9(get_board_from_file: Board) -> None:
    # type_4
    board: Board = get_board_from_file

    board.houses[5][4].pop([2, 4])
    board.houses[5][7].pop([5, 8])
    board.houses[8][3].pop(8)

    assert all(5 in board.houses[5][i] for i in [4, 6])
    assert all(8 in board.houses[5][i] for i in [4, 6])
    assert all(5 in board.houses[8][i] for i in [7, 9])
    assert all(8 in board.houses[8][i] for i in [7, 9])

    res = board.check_hidden_rectangle_type_4()
    assert res is True

    assert all(5 in board.columns[4][i] for i in [5, 9])
    assert all(8 in board.columns[4][i] for i in [5])
    assert all(5 in board.columns[6][i] for i in [5, 7])
    assert board.houses[8][9] == 8
