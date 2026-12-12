                             _____  __   __ ______   _____  _     _ _     _
                            |_____]   \_/   |     \ |     | |____/  |     |
                            |          |    |_____/ |_____| |    \_ |_____|

# Pydoku Sudoku Solver

[![CodeQL Advanced](https://github.com/blaholl/Pydoku/actions/workflows/codeql.yml/badge.svg)](https://github.com/blaholl/Pydoku/actions/workflows/codeql.yml)  [![Python application](https://github.com/blaholl/Pydoku/actions/workflows/python-app.yml/badge.svg)](https://github.com/blaholl/Pydoku/actions/workflows/python-app.yml)  ![Python Version](https://img.shields.io/python/required-version-toml?tomlFilePath=https%3A%2F%2Fraw.githubusercontent.com%2Fblaholl%2FPydoku%2Fmain%2Fpyproject.toml)

A complex, automated Sudoku puzzle solver that uses programmatic implementations of known Sudoku techniques rather than brute force.

## Goal
To create a Sudoku solver that relies solely on logic, rather than any sort of probability. The program will seek to implement this logic using an iterative, recursive application of the logic depending on board state.

## Test Status
Testing is based on running the application against puzzles taken from the `Good Sudoku` app.  In the `Good` section of the app, every tenth puzzle is a more difficult "skull" puzzle that still only uses the techniques appropriate to that puzzle's level.

The goal is to test against 100 games per category and then a further 100 "skull" games for the `Pro`, `Impossible 1`, and `Impossible 2` categories, for a total of 800 test games.

Current results:
|  Complete | Level | Solves | Total | % |
| :---: | --- | ---: | ---: | ---: |
| <ul><li>- [x] </li></ul> | Beginner | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Advanced | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Expert | 100 | 100 | 100% |
| <ul><li>- [x] </li></ul> | Pro | 100 | 100 | 100% |
| <ul><li>- [ ] </li></ul> | Impossible 1 (Core) | 61 | 75 | 81.33% |
| <ul><li>- [ ] </li></ul> | Impossible 2 (Extended) | - | - | - |
|  | **Total** | **461** | **475** | **96.84%** |

## TODO
### Application
* [ ] Documentation
  * [ ] Add docstrings
  * [ ] Add module-level docs
  * [ ] Add sphinx pages
* [ ] Logging
  * [ ] Add logging to existing commands
* [ ] CLI Options
  * [ ] Add tests for `Add` command
  * [x] Add `All` command
  * [ ] Add tests for `All` command
  * [ ] Add tests for `Solve` command
* [ ] Build cache for storing technique results

### Gameplay
* [ ] Build remainder of techniques
* [ ] Add option to Board techniques to process individual containers and full sightlines
* [ ] Add remaining Impossible 1 puzzles (50/100)
* [ ] Add Impossible 2 puzzles
* [ ] Abstract technique __call__ methods to iterate over an abstracted function in order to call a returning methods directly.
* [ ] Add container attribute to `Result` class.

## Techniques

### Implemented

| 22 / 42 (52.38%) |
|-|

<details>
<summary>View all techniques</summary>

* [x] Advanced (5/5)
  * [x] Naked Single
  * [x] Hidden Single
  * [x] Naked Pair
  * [x] Locked Candidate
  * [x] Pointing Tuple
* [x] Expert (3/3)
  * [x] Hidden Pair
  * [x] Naked Triple
  * [x] X-Wing
* [x] Pro (4/4)
  * [x] Hidden Triple
  * [x] Naked Quadruple
  * [x] Y-Wing
  * [x] Avoidable Rectangle
* [ ] Impossible 1 (Core) (10/13)
  * [x] XYZ-Wing
  * [x] Hidden Quadruple
  * [ ] Unique Rectangle
      * [x] Type 1
      * [x] Type 2
      * [ ] Type 3 (Pointing Rectangle)
      * [ ] Type 4
      * [ ] Type 5
  * [x] Hidden Rectangle
    * [x] Type 1
    * [x] Type 2
    * [x] Type 3 - UR Type 6
    * [x] Type 4
  * [x] Swordfish
  * [x] Jellyfish
* [ ] Impossible 2 (Extended) (0/7)
  * [ ] Skyscraper
  * [ ] 2-String Kite
  * [ ] Empty Rectangle
  * [ ] Color Chain - Remote Pairs?
  * [ ] Finned X-Wing
  * [ ] Finned Swordfish
  * [ ] Finned Jellyfish
* [ ] Other (0/10)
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

## Usage
Pydoku uses a JSON file to store its puzzles as a list-of-lists. The file is organized with the `level` of the puzzle as the top-level key and numbered keys corresponding with puzzle.

### Solve
```python
Usage: pydoku solve [OPTIONS] [FILEPATH]

Positional arguments:
  [FILEPATH]  Path of the file to import. [Default: puzzles.json]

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
  -d, --debug                     Flag to log level to DEBUG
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

### Run-all
```python
Usage: pydoku run-all [OPTIONS] [FILEPATH]

Positional arguments:
  [FILEPATH]  Path of the file to import. [Default: puzzles.json]

Options:
  -l, --level [beginner|advanced|expert|pro|impossible|extended]
                                  Level of the puzzle to retrieve.
  -s, --start INTEGER             Puzzle to start from
  -r, --range INTEGER             Specified range to only run a subset of the
                                  total number of puzzles.
  --verify                        Flag to display container-level verification
                                  at end of run.
  --loglevel [debug|info|warning|error|critical]
                                  Level of the puzzle to retrieve.
  --view                          View the completed puzzle.
  --stats                         View completion stats.
  --timer                         View total time.
  -h, --help                      Show this message and exit.
```

### Check
```python
Usage: pydoku check [OPTIONS] [FILEPATH]

Positional arguments:
  [FILEPATH]  Path of the file to import. [Default: puzzles.json]

Options:
  -l, --level [beginner|advanced|expert|pro|impossible|extended]
                                  Level of the puzzle to retrieve.
  -p, --puzzle INTEGER            Number of the puzzle to retrieve under each
                                  level's top-level key.
  --populate                      Populate the board or leave only initial
                                  values.
  -h, --help                      Show this message and exit.
```