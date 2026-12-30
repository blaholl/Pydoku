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
    [(49, "extended")],
    indirect=True,
)
def test_steps(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file

    board.naked_single()
    board.hidden_single()
    board.hidden_single()
    board.hidden_single()
    board.naked_single()
    board.hidden_single()
    board.naked_single()
    board.hidden_single()
    board.naked_single()
    board.hidden_single()

    board.locked_candidate()
    board.pointing_tuple()

    board.naked_triple()
    board.naked_double()
    board.naked_single()
    board.naked_single()
    board.naked_single()
    board.hidden_single()
    board.naked_single()
    board.hidden_single()

    board.y_wing()
    board.hidden_single()

    board.hidden_rectangle_type_2()
    board.hidden_rectangle_type_3()

    board.show()
    board.two_string_kite()

    board.show()
