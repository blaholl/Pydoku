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
    [(10, "impossible")],
    indirect=True,
)
def test_impossible_puzzle_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.populate()

    board.check_naked_single()
    board.check_hidden_single()
    board.check_hidden_single()
    board.check_naked_single()
    board.check_hidden_single()
    board.check_naked_single()

    board.check_naked_double()
    board.check_hidden_double()
    board.check_hidden_single()
    board.check_locked_candidate()

    board.check_naked_triple()
    board.check_xyz_wing()
    board.check_unique_rectangle()
    board.check_hidden_single()
    board.check_naked_single()

    board.check_jellyfish()
    board.check_hidden_rectangle_type_1()
    # board.check_hidden_rectangle_type_2()

    board.show()
