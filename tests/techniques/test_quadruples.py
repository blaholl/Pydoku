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


@pytest.skip("Not Implemented", allow_module_level=True)
@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "naked_quadruple")],
    indirect=True,
)
def test_naked_quadruple_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(1, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_1(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(2, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_2(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(3, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_3(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(4, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_4(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()


@pytest.mark.skip("Not Implemented")
@pytest.mark.parametrize(
    "get_board_from_file",
    [(5, "hidden_quadruple")],
    indirect=True,
)
def test_hidden_quadruple_5(get_board_from_file: Board) -> None:
    board: Board = get_board_from_file
    board.show()
