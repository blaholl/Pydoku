from pathlib import Path

import pytest

from pydoku.objects import Board


@pytest.skip("For trouble shooting", allow_module_level=True)
@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.mark.parametrize(
    "get_board_from_file",
    [(13, "impossible")],
    indirect=True,
)
def test_steps(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.populate()

    board.naked_single()
    board.hidden_single()
    board.naked_single()
    board.naked_single()

    board.hidden_double()
    board.naked_double()
    board.locked_candidate()
    board.naked_triple()
    board.swordfish()

    board.unique_rectangle_type_1()
    board.unique_rectangle_type_2()

    board.naked_single()
    board.naked_single()
    board.naked_single()
    board.naked_single()
    board.naked_single()
    board.naked_single()
    board.hidden_single()
    board.naked_single()
    board.naked_single()

    board.naked_double()

    board.unique_rectangle_type_1()
    # board.unique_rectangle_type_4()

    board.show()
