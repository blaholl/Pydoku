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
    # House 9 5,8
    # House 6 2,5,8
    assert all(5 in board.houses[9][i] for i in [5, 6])
    assert all(8 in board.houses[9][i] for i in [5, 6])

    assert all(2 in board.houses[6][i] for i in [7, 8, 9])
    assert all(5 in board.houses[6][i] for i in [8, 9])
    assert all(8 in board.houses[6][i] for i in [7, 8, 9])

    res = board.check_unique_rectangle_type_2()
    print(res)

    # assert all(5 in board.houses[9][i] for i in [5, 6])
    # assert all(8 in board.houses[9][i] for i in [5, 6])

    # assert all(2 in board.houses[6][i] for i in [8, 9])
    # assert all(2 not in board.houses[6][i] for i in [7])

    # assert all(5 in board.houses[6][i] for i in [8, 9])
    # assert all(8 in board.houses[6][i] for i in [7, 8, 9])
    board.show(verify=False)


@pytest.mark.skip("not implmented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 4 4,7
    # House 7 3,4,7
    board.show()


@pytest.mark.skip("not implmented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 1 1,8
    # House 3 1,2,8
    board.show()


@pytest.mark.skip("not implmented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("not implmented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_2")],
    indirect=True,
)
def test_ur_type_2_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 3 4,2
    # House 1 2,4,5
    board.show()
