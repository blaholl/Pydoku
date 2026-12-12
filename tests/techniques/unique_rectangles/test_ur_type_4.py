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
    # House 6 1,3
    # House 1,3
    # House 8 3,6
    # House 9 3,6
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
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 1 2,3
    # House 7 5,6
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 4 1,3
    # House 1 1,3
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_4")],
    indirect=True,
)
def test_ur_type_4_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    # House 2 2,8
    # House 3 2,8
    board.show()
