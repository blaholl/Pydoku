import logging
from pathlib import Path
from typing import TYPE_CHECKING

from .utils.logger import set_log

if TYPE_CHECKING:
    from .commands.solve.solve import Level
    from .objects import Board


class Solver:
    def __init__(self, board: Board) -> None:
        self.board: Board = board

    @classmethod
    def open(cls, puzzle_path: Path, level: Level, puzzle: int, populate: bool = True) -> Board:
        from .objects import Board

        board: Board = Board.from_puzzle(puzzle_path=puzzle_path, level=level, num=puzzle)
        if populate:
            board.populate()

        return cls(board)

    @classmethod
    def run_all(cls, puzzle: list[list[int]]) -> Board:
        from .objects import Board

        board: Board = Board(puzzle=puzzle)
        board.populate()

        return cls(board)

    def cleanup(self) -> bool:
        if self.board.check_naked_single():
            if v := self.board.verify():
                return v
            self.cleanup()

        if self.board.check_hidden_single():
            if v := self.board.verify():
                return v
            self.cleanup()

        return self.board.verify()

    def solve(self, rounds: int = 3) -> None:
        solved: bool = False
        round: int = 1
        while solved is False or round <= rounds:
            set_log(msg=f"Round {round}/{rounds}", level=logging.INFO, fn="solve")
            if self.board.verify():
                solved = True
                set_log(msg=f"Puzzle solved, round: {round}", level=logging.INFO, fn="solve")
                break

            set_log(msg="Executing puzzle solver", level=logging.INFO, fn="solve")
            res = self.run()
            if res is True:
                solved = True
                set_log(msg=f"Puzzle solved, round: {round}", level=logging.INFO, fn="solve")
                break

            set_log(msg="Executing mid game techniques", level=logging.INFO, fn="solve")
            res = self.mid_1()
            if res is True:
                solved = True
                set_log(msg=f"Puzzle solved, round: {round}", level=logging.INFO, fn="solve")
                break

            # set_log(msg="Executing hidden rectangles", level=logging.INFO, fn="solve")
            # res = self.find_hidden_rectangles()
            # if res is True:
            #     solved = True
            #     set_log(msg=f"Puzzle solved, round: {round}", level=logging.INFO, fn="solve")
            #     break

            if round >= rounds:
                set_log(
                    msg=f"Max rounds ({rounds}) exceeded",
                    level=logging.INFO,
                    fn="solve",
                )
                break
            round += 1

        return self.board.verify()

    def run(self) -> None:
        if self.cleanup():
            return True

        if self.board.check_naked_double():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_double():
            self.board.check_naked_double()
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_locked_candidate():
            # self.board.check_hidden_double()
            # self.board.check_naked_double()
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_pointing_tuple():
            # self.board.check_hidden_double()
            # self.board.check_naked_double()
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_naked_triple():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_triple():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_locked_candidate():
            if any(
                [self.board.check_pointing_tuple(), self.board.check_hidden_double(), self.board.check_naked_double()]
            ):
                self.find_hidden_rectangles()
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_x_wing():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_y_wing():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_swordfish():
            if self.cleanup():
                return True
            else:
                pass

        return False

    def mid_1(self) -> bool:
        if self.board.check_hidden_triple():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_xyz_wing():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_naked_quadruple():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_quadruple():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_locked_candidate():
            if any(
                [self.board.check_pointing_tuple(), self.board.check_hidden_double(), self.board.check_naked_double()]
            ):
                self.find_hidden_rectangles()
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_avoidable_rectangle():
            if self.cleanup():
                return True
            else:
                pass

        self.find_unique_rectangles()

        if self.board.check_jellyfish():
            if self.cleanup():
                return True
            else:
                pass

        self.find_hidden_rectangles()

        return False

    def find_unique_rectangles(self) -> bool:
        if self.board.check_unique_rectangle_type_1():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_unique_rectangle_type_2():
            if self.cleanup():
                return True
            else:
                pass

        # if self.board.check_unique_rectangle_type_3():
        #     if self.cleanup():
        #         return True
        #     else:
        #         pass

        if self.board.check_unique_rectangle_type_4():
            if self.cleanup():
                return True
            else:
                pass

        # if self.board.check_unique_rectangle_type_5():
        #     if self.cleanup():
        #         return True
        #     else:
        #         pass

    def find_hidden_rectangles(self) -> bool:
        if self.board.check_hidden_rectangle_type_1():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_rectangle_type_2():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_rectangle_type_3():
            if self.cleanup():
                return True
            else:
                pass

        if self.board.check_hidden_rectangle_type_4():
            if self.cleanup():
                return True
            else:
                pass

        return False
