from pathlib import Path

import pytest

from pydoku.objects import Board


@pytest.skip("Not implements", allow_module_level=True)
@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/test-puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "ur_type_3")],
    indirect=True,
)
def test_ur_type_3_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()
