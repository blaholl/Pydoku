import sys

import more_itertools as mi

SPECIAL_CHARACTERS: str = ".+-*/="

MAP: dict[str, str] = {".": "000", "=": "00", "*": "0000"}


def input_row(row_num: int) -> list[int]:
    row = input(f"Row {row_num} > ")

    match row.lower():
        case "q":
            sys.exit(0)
        case "help":
            print("help")
            sys.exit(0)
        case _:
            if any(char in row for char in MAP):
                row = check_special_characters(row)

            if not row.isnumeric():
                print("Invalid input, please try again.")
                input_row(row_num)

            valid_row = validate_row(row)
            if confirm_row(valid_row):
                return valid_row
            else:
                input_row(row_num)


def check_special_characters(row: str) -> str:
    for char in row:
        row = row.replace(char, MAP.get(char, char))

    return row


def validate_row(row_str: str) -> list[int]:
    row = [i for i in row_str]

    if len(row) != 9:
        while len(row) < 9:
            row.append(0)

    row = [int(i) for i in row]
    return row


def confirm_row(valid_row: list[int]) -> bool:
    print(valid_row)
    confirmation: str = input("Confirm row? [y/n] > ")

    match confirmation.lower():
        case "y":
            return True
        case "n":
            return False
        case "q":
            sys.exit(0)
        case _:
            return True


def build_puzzle_from_string(string: str) -> list[list[int]]:
    assert len(string) == 81
    puzzle: list[list[int]] = []

    groups = mi.batched(string, 9)

    for group in groups:
        row: list[int] = [int(g) for g in group]
        puzzle.append(row)

    return puzzle
