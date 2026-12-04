                                 _____  __   __ ______   _____  _     _ _     _
                                |_____]   \_/   |     \ |     | |____/  |     |
                                |          |    |_____/ |_____| |    \_ |_____|

# Pydoku Sudoku Solver

[![CodeQL Advanced](https://github.com/blaholl/Pydoku/actions/workflows/codeql.yml/badge.svg)](https://github.com/blaholl/Pydoku/actions/workflows/codeql.yml)  [![Python application](https://github.com/blaholl/Pydoku/actions/workflows/python-app.yml/badge.svg)](https://github.com/blaholl/Pydoku/actions/workflows/python-app.yml)

A complex, automated Sudoku puzzle solver that uses programmatic implementations of known Sudoku techniques rather than brute force.

## Goal
To create a Sudoku solver that relies solely on logic, rather than any sort of probability. The program will seek to implement this logic using an iterative, recursive application of the logic depending on board state.

## Usage
Pydoku uses a JSON-file to store its puzzles as a list-of-lists. The file is organized with the `level` of the puzzle as the top-level key and numbered keys corresponding with puzzle.

### Solve
```python
Usage: pydoku solve [OPTIONS]

Options:
  -l, --level [beginner|advanced|expert|pro|impossible|extended]
                                  Level of the puzzle to retrieve.
  -p, --puzzle INTEGER            Number of the puzzle to retrieve under each
                                  level's top-level key.
  -r, --rounds INTEGER            Number of rounds to run the parser.
                                  [default: 3]
  --verify                        Flag to display container-level verification
                                  at end of run.
  -v, --verbose                   Flag to log level to INFO.
  -d, --debug                     Flag to log level to DEBUG.
  -h, --help                      Show this message and exit.
```

### Add
```python
Usage: pydoku add [OPTIONS] [FILEPATH]

Positional arguments:
  [FILEPATH]  Path of the file to import.

Options:
  -l, --level TEXT  Top-level key to which to add the puzzle. Should be
                    snake_case.
  -n, --new TEXT    Creates a new top-level key. Should be snake_case.
  -h, --help        Show this message and exit.
```

## Test Status
Testing is based on running the application against puzzles taken from the `Good Sudoku` app.  In the `Good` section of the app, every tenth puzzle is a more difficult "skull" puzzle that still only uses the techniques appropriate to that puzzle's level.

The goal is to test against 100 games per category and then a further 100 "skull" games in each category.

Current results:
|  Complete | Level | Solves | Total | % |
| :---: | --- | ---: | ---: | ---: |
| <ul><li>- [x] </li></ul> | Beginner | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Advanced | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Expert | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Pro | 100 | 100 | 100% |
| <ul><li>- [ ] </li></ul> | Impossible 1 (Core) | 11 | 30 | 36.67% |
| <ul><li>- [ ] </li></ul> | Impossible 2 (Extended) | - | - | - |
|  | **Total** | **411** | **430** | **95.58%** |

## TODO
### Application
* [ ] Documentation
  * [ ] Add docstrings
  * [ ] Add module-level docs
  * [ ] Add sphinx pages
* [ ] Logging
  * [ ] Add logging to already-built commands
* [ ] CLI Options
  * [ ] Add tests for `Add` command
  * [ ] Add `All` command

### Gameplay
* [ ] Build remainder of techniques
* [ ] Add option to Board techniques to process individual containers and full sightlines
* [ ] Add remaining Impossible 1 puzzles (starting at 131)
* [ ] Add Impossible 2 puzzles

## Techniques

### Implemented

| 14 / 43 (32.56%) |
|-|

<details>
<summary>View</summary>

* [x] Advanced (5)
  * [x] Naked Single
  * [x] Hidden Single
  * [x] Naked Pair
  * [x] Locked Candidate
  * [x] Pointing Tuple
* [x] Expert techniques (3)
  * [x] Hidden Pair
  * [x] Naked Triple
  * [x] X-Wing
* [x] Pro techniques (4)
  * [x] Hidden Triple
  * [x] Naked Quadruple
  * [x] Y-Wing
  * [x] Avoidable Rectangle
* [ ] Define Impossible 1 (Core) techniques (14)
  * [x] XYZ-Wing
  * [x] Hidden Quadruple
  * [ ] Unique Rectangle
      * [ ] Type 1
      * [ ] Type 2A
      * [ ] Type 2B
      * [ ] Type 2C
      * [ ] Type 3A
      * [ ] Type 3B
      * [ ] Type 4a
      * [ ] Type 4B
      * [ ] Type 5
  * [ ] Hidden Rectangle
  * [ ] Swordfish
  * [ ] Jellyfish
* [ ] Define Impossible 2 (Extended) techniques (7)
  * [ ] Skyscraper
  * [ ] 2-String Kite
  * [ ] Empty Rectangle
  * [ ] Color Chain - Remote Pairs?
  * [ ] Finned X-Wing
  * [ ] Finned Swordfish
  * [ ] Finned Jellyfish
* [ ] Other techniques (10)
  * [ ] Crane
  * [ ] 3D-Medusa
  * [ ] XY-Chain
  * [ ] AIC
  * [ ] W-Wing
  * [ ] ALS
  * [ ] X-Cycle
  * [ ] Bi-Value Universal Grave (BUG+1)
  * [ ] Sue de Coq
  * [ ] Turbot Fish
</details>