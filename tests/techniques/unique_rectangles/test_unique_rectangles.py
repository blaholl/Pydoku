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
    [(1, "ur_type_1")],
    indirect=True,
)
def test_ur_type_1_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()

    assert 5 in board.houses[7][8]

    res = board.check_unique_rectangle_type_1()
    assert res is True

    assert board.houses[7][8].solved
    assert board.houses[7][8].solution == 5


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_1")],
    indirect=True,
)
def test_ur_type_1_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()

    assert 7 in board.houses[1][2]

    res = board.check_unique_rectangle_type_1()
    assert res is True

    assert board.houses[1][2].solved
    assert board.houses[1][2].solution == 7


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_1")],
    indirect=True,
)
def test_ur_type_1_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.check_naked_double()

    assert all(i in board.houses[6][8] for i in [1, 3, 6, 7])

    res = board.check_unique_rectangle_type_1()
    assert res is True

    assert all(i not in board.houses[6][8] for i in [3, 7])
    assert all(i in board.houses[6][8] for i in [1, 6])


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_1")],
    indirect=True,
)
def test_ur_type_1_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    assert all(i in board.houses[9][5] for i in [3, 6, 7])

    res = board.check_unique_rectangle_type_1()
    assert res is True

    assert board.houses[9][5].solved
    assert board.houses[9][5].solution == 7


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_1")],
    indirect=True,
)
def test_ur_type_1_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.houses[7][1].pop(7)
    board.houses[7][7].pop(4)
    board.houses[7][7].pop(5)
    board.houses[7][8].pop(7)
    assert all(i in board.houses[7][2] for i in [4, 5, 7])

    res = board.check_unique_rectangle_type_1()
    assert res is True

    assert board.houses[7][2].solved
    assert board.houses[7][2].solution == 7
