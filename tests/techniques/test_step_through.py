from pathlib import Path

import pytest

from pydoku.objects import Board


@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.skip("For trouble shooting", allow_module_level=True)
@pytest.mark.parametrize(
    "get_board_from_file",
    [(19, "impossible")],
    indirect=True,
)
def test_impossible_puzzle_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.populate()

    board.show()
