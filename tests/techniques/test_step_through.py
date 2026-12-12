from pathlib import Path

import pytest

from pydoku.objects import Board


# @pytest.skip("For trouble shooting", allow_module_level=True)
@pytest.fixture(params=["puzzle", "level"])
def get_board_from_file(request: pytest.FixtureRequest) -> Board:
    puzzle, level = request.param
    file_path: Path = Path("./tests/data/puzzles.json")

    board: Board = Board.from_puzzle(puzzle_path=file_path, level=level, num=puzzle)
    board.populate()
    return board


@pytest.mark.parametrize(
    "get_board_from_file",
    [(58, "impossible")],
    indirect=True,
)
def test_steps(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.populate()

    board.check_naked_single()
    board.check_hidden_single()
    board.check_hidden_single()

    board.check_hidden_double()
    board.check_hidden_single()
    board.check_naked_single()
    board.check_naked_double()
    board.check_hidden_single()
    board.check_naked_single()
    board.check_locked_candidate()
    board.check_locked_candidate()

    board.check_naked_triple()
    board.check_naked_quadruple()
    board.check_hidden_single()
    board.check_naked_single()

    board.check_hidden_rectangle_type_2()
    board.check_hidden_single()
    board.check_naked_single()

    board.check_naked_double()
    board.check_hidden_double()
    board.check_pointing_tuple()
    board.check_naked_single()
    board.check_hidden_single()

    board.check_locked_candidate()
    board.check_hidden_double()
    board.check_naked_double()

    board.check_hidden_rectangle_type_3()

    board.show()
