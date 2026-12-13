_This project has been created as part of the 42 curriculum by booz, ahusainow._

# A-Maze-ing

## Description

A-Maze-ing is a maze generator written in Python. It reads a configuration
file, generates a maze (either a _perfect_ maze with exactly one path between
any two cells, or a Pac-Man-style board with several loops), places a "42"
pattern made of fully closed cells in the middle, and writes the result to a
file in a hexadecimal wall format. The generation logic is a reusable class,
`MazeGenerator`, packaged as `mazegen`.

## Instructions

Requirements: Python 3.10 or later.

```bash
make install     # installs dependencies, flake8, mypy and build
make run         # python3 a_maze_ing.py config.txt
make debug       # runs the program under pdb
make lint        # flake8 + mypy with the subject's flags
make clean       # removes caches and build folders
make package     # rebuilds mazegen-1.0.0-py3-none-any.whl
```

Or directly:

```bash
python3 a_maze_ing.py config.txt
```

## Configuration file

One `KEY=VALUE` pair per line. Empty lines and lines starting with `#` are
ignored. Keys are not case sensitive; spaces around keys and values are ignored.

| Key           | Required | Meaning                              | Example                |
| ------------- | -------- | ------------------------------------ | ---------------------- |
| `WIDTH`       | yes      | number of columns                    | `WIDTH=20`             |
| `HEIGHT`      | yes      | number of rows                       | `HEIGHT=15`            |
| `ENTRY`       | yes      | entry cell as `x,y` (column,row)     | `ENTRY=0,0`            |
| `EXIT`        | yes      | exit cell as `x,y` (column,row)      | `EXIT=19,14`           |
| `OUTPUT_FILE` | yes      | name of the output file              | `OUTPUT_FILE=maze.txt` |
| `PERFECT`     | yes      | `True` or `False`                    | `PERFECT=True`         |
| `SEED`        | no       | whole number for a reproducible maze | `SEED=42`              |

Limits checked by the program (each one gives a clear error message):

- `WIDTH` and `HEIGHT` between 1 and 100 for `PERFECT=True`, between 3 and 100
  for `PERFECT=False` (smaller boards can't have two independent loops). The
  upper limit keeps the recursion of the perfect generator within Python's
  stack.
- `ENTRY` and `EXIT` inside the maze, different from each other, and not on a
  cell of the "42" pattern.
- Unknown keys, missing required keys, and invalid values (non-integers,
  malformed `x,y` coordinates, out-of-bounds values, or non-boolean `PERFECT`
  values) are rejected.

If the maze is too small for the "42" pattern, it is left out and an error
message is printed.

## Maze generation algorithms

**`PERFECT=True`: recursive backtracker (randomized depth-first search).**
All walls start closed. From the entry cell, the generator picks the four
directions in random order; for every direction whose neighbour is inside the
maze and not visited yet, it recurses into the neighbour and opens the wall
between them. Each cell is entered exactly once, so the open walls form a
spanning tree: every cell is reachable and there are no loops.

**`PERFECT=False`: cell-by-cell rule.** The grid is filled row by row. Every
cell must end up with at least two open walls, at least one closed wall, and
must open at least one wall itself. Walls are shared objects between
neighbours, so a decision is seen by both cells. Walls of the outer border and
of the "42" are _unlinked_ (each side has its own object), which is how a cell
recognises them and never opens them. If a cell can't reach two openings, it
reopens a closed wall that a neighbour set before. The result is connected,
has many loops, no 3x3 open area, and only the two dead-ends that the shape
of the "2" forces.

**Shortest path: breadth-first search** through open walls only, so the first
route that reaches the exit is a shortest one (works in both modes).

### Why these algorithms

- **Recursive backtracker** for perfect mazes: it is short, easy to explain
  and always produces a perfect maze, because every cell is entered exactly
  once and a wall is only opened towards an unvisited cell. Its long,
  winding corridors also fit the subject's description of a perfect maze.
- **Cell-by-cell rule** for non-perfect mazes: a custom algorithm designed
  for this project. Requiring at least two openings per cell removes dead-ends
  almost entirely and creates many loops (the subject's Pac-Man board), while
  requiring at least one wall per cell keeps large open areas rare. Treating
  the outer border and the "42" the same way (unlinked walls) lets one rule
  handle both.
- **Breadth-first search** for the solution, because it explores cells in
  order of distance and therefore always returns a shortest path, also in a
  maze with loops, where a depth-first search would only find _a_ path.

## Output file

One hexadecimal digit per cell, one row per line. Bit 0 = North, 1 = East,
2 = South, 3 = West; a closed wall sets its bit to 1 (so the "42" cells are
`F`). After an empty line come the entry (`x,y`), the exit (`x,y`) and the
shortest path as `N`/`E`/`S`/`W` letters, each on its own line.

## Display and interactions

The maze is drawn in the terminal with ASCII characters and ANSI colours:
`S` is the entry, `E` the exit, `*` marks the shortest path and `###` the
"42" cells. While the program runs, a menu offers:

1. generate a new maze (the output file is rewritten),
2. show / hide the shortest path,
3. change the wall colour,
4. change the colour of the "42",
5. quit.

## Reusable module: `mazegen`

The whole generator is the `MazeGenerator` class in the `mazegen` package.
The built package is `mazegen-1.0.0-py3-none-any.whl` at the root of this
repository; rebuild it with `make package` (or `python3 -m build`).

Install it in another project:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

Basic example:

```python
from mazegen import MazeGenerator

maze = MazeGenerator(width=20, height=15, entry=(0, 0), exit=(19, 14),
                     perfect=True, seed=42)
maze.generate()          # build a maze (call again for a new one)
path = maze.solve()      # shortest path as letters, e.g. "ESSE..."
```

Parameters: `width`, `height`, `entry` and `exit` as `(x, y)`, `perfect`
(`True`/`False`), `seed` (`None` for a random maze; the same seed always gives
the same maze).

Accessing the result:

- `maze.matrix[row][col]` is a cell: a list of 4 walls in the order
  North, East, South, West; each wall is a one-element list, `[1]` = closed,
  `[0]` = open.
- `maze.solve()` returns a shortest path from entry to exit as `N/E/S/W`.
- `maze.pattern_cells()` returns the cells of the "42" as `(x, y)`.

## Resources

- Jamis Buck, _Mazes for Programmers_ (Pragmatic Bookshelf, 2015) and his
  blog posts on maze algorithms: https://weblog.jamisbuck.org/
- Wikipedia, "Maze generation algorithm":
  https://en.wikipedia.org/wiki/Maze_generation_algorithm
- Wikipedia, "Breadth-first search":
  https://en.wikipedia.org/wiki/Breadth-first_search
- Python documentation: `random`, `collections.deque`,
  packaging with `pyproject.toml`: https://packaging.python.org/
- Pydantic (`BaseModel`, validators) and `python-dotenv` for configuration
  parsing and validation

### Use of AI

This `README.md` was generated using AI and reviewed by the team. AI tools
(Claude and Gemini) were also used as a development assistant for the following
tasks and parts of the project:

- **Concepts and design:** explaining Python concepts (object references,
  `sys.getrefcount`, variable scope, recursion, and DFS vs. BFS).
- **Code review and debugging:** reviewing the maze generator logic step by step
  and identifying edge-case bugs.
- **Testing:** writing test scripts to validate both generators across
  thousands of random seeds and grid sizes.
- **Project structure and boilerplate:** structuring the `MazeGenerator` class,
  configuration parsing, BFS `solve()`, hexadecimal output, terminal display,
  and project configuration files (`Makefile`, `pyproject.toml`), all of which
  were reviewed and verified by the team.

## Team and project management

- **Roles:**
  - `booz`: Maze generation algorithms (recursive backtracker and non-perfect
    cell-by-cell rule), core `MazeGenerator` class, terminal
    visualization and interactive menu, and seed/edge-case testing.
  - `ahusainow`: Configuration parsing, hexadecimal output formatting, `mazegen` packaging, and documentation.
- **Planning:** We started by implementing the non-perfect generator (the
  custom cell-by-cell rule), then integrated the "42" pattern, and followed
  with the recursive backtracker for perfect mazes. Packaging, configuration
  parsing, display, and output formatting were completed afterward. In future
  projects, we would define the class interface and output format up front.
- **What worked well:** Testing a large number of random seeds early on quickly
  surfaced corner cases in the cell-by-cell rule (dead-ends, 3x3 open areas,
  and cells isolated by the "42" pattern).
- **What could be improved:** The non-perfect generator relies on CPython's
  reference counting (`sys.getrefcount`) to detect border walls; an explicit
  border flag per wall would be cleaner and portable. The recursive generator
  also limits the maze size to 100x100 to stay within Python's recursion limit.
- **Tools:** Python 3, VS Code, WSL (Ubuntu), git, flake8, mypy, pydantic,
  python-dotenv, and AI assistants (Claude, Gemini).
