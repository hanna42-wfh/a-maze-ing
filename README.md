*This project has been created as part of the 42 curriculum by mradkovi, hpiotrow.*

# A-Maze-ing

## Description

A-Maze-ing is a Python maze generator and terminal application. It reads maze settings from a configuration file, generates a maze, writes the maze using hexadecimal wall values, and displays it as ASCII art.

The maze engine supports a perfect-maze mode and a non-perfect mode with additional passages. The application can show or hide a shortest path, regenerate the maze, and change wall colours.

## Instructions

### Requirements

- Python 3.10 or later
- `make`

### Installation

From the repository root, create a virtual environment and install the development tools:

```bash
make install
```

### Run

```bash
make run
```

The default settings are read from `config.txt`. To use another configuration file:

```bash
.venv/bin/python a_maze_ing.py path/to/config.txt
```

The application writes the maze to the configured output file and displays it in the terminal.

### Controls

- `p`: show or hide the solution path
- `r`: generate and save another maze
- `c`: choose a wall colour
- `q`: quit

### Development checks

```bash
make test
make lint
```

### Build and install the reusable module

Build the package from the repository root:

```bash
.venv/bin/python -m build --outdir .
```

Install the generated wheel with:

```bash
.venv/bin/python -m pip install ./mazegen-1.0.0-py3-none-any.whl
```

Use the module name configured in `pyproject.toml` when importing it.

## Configuration file

The config file contains one `KEY=VALUE` pair per line. Blank lines and lines beginning with `#` are ignored.

Example:

```text
# Maze dimensions in cells
WIDTH=20
HEIGHT=25

# Coordinates use x,y, with (0,0) at the top-left
ENTRY=0,0
EXIT=19,24

# Output file path
OUTPUT_FILE=maze.txt

# True creates a perfect maze; False enables extra passages
PERFECT=False

# Optional integer seed for repeatable generation
SEED=42
```

| Key | Required | Meaning |
|---|---|---|
| `WIDTH` | Yes | Maze width in cells; must be a positive integer |
| `HEIGHT` | Yes | Maze height in cells; must be a positive integer |
| `ENTRY` | Yes | Entry cell as `x,y`, inside the maze |
| `EXIT` | Yes | Exit cell as `x,y`, inside the maze and different from entry |
| `OUTPUT_FILE` | Yes | Path where the encoded maze is written |
| `PERFECT` | Yes | `True` or `False` |
| `SEED` | No | Integer used to make random generation repeatable |

Coordinates are represented as `(x, y)`. The grid is indexed as `grid[y][x]`.

## Output format

Each maze cell is represented by one hexadecimal digit. Rows are written from top to bottom, with one line per row. After the grid, the file contains a blank line followed by the entry, exit, and solution path on separate lines.

The wall bits are:

| Bit value | Direction |
|---:|---|
| 1 | North |
| 2 | East |
| 4 | South |
| 8 | West |

A set bit means the wall is closed. For example, hexadecimal `A` is binary `1010`, so the cell has closed east and west walls.

## Maze generation algorithm

The generator uses an iterative depth-first search (DFS), also known as a recursive-backtracker approach implemented with a stack:

1. Begin with all walls closed.
2. Start at the entry cell and mark it visited.
3. Choose a random unvisited, non-blocked neighbour.
4. Open the shared wall between the current cell and that neighbour, then visit it.
5. If there are no unvisited neighbours, backtrack using the stack.
6. In non-perfect mode, open additional internal walls to create loops.

The solution is found using breadth-first search (BFS), which explores reachable cells in increasing number of steps and returns a shortest route from entry to exit.

### Why this algorithm

Depth-first search is straightforward to implement and produces a connected maze by carving passages between visited cells. A stack avoids relying on Python recursion depth. BFS is used for the solution because it finds a shortest path when each move has equal cost.

## Reusable generator

The reusable generator is provided in `MAZE_GENERATOR.py` (update this filename if the packaged module uses another name). Example usage:

```python
from MAZE_GENERATOR import MazeGenerator

maze = MazeGenerator(
    width=20,
    height=25,
    entry=(0, 0),
    exit_=(19, 24),
    perfect=True,
    seed=42,
)
maze.generate()

grid = maze.get_grid()
solution = maze.get_solution()
blocked_cells = maze.get_42_cells()
```

- `get_grid()` returns rows of integer wall bitmasks, indexed as `grid[y][x]`.
- `get_solution()` returns a string of `N`, `E`, `S`, and `W` directions.
- `get_42_cells()` returns the blocked pattern cells as `(x, y)` coordinates.

The maze engine is separated from the command-line application so another Python project can import and reuse it.

## Team and project management

### Roles

- **Person A — Maze engine:** implemented the reusable generator, maze carving, wall handling, pathfinding, and 42-pattern data.
- **Person B — Application:** implemented config parsing, CLI flow, hexadecimal output, ASCII display, user controls, and app-level tests.
- **Together:** agreed on the interface, integrated the components, and tested the combined project.

Replace “Person A” and “Person B” with the team members’ names or logins if required.

### Planning and evolution

The initial plan was to agree on the engine interface first, then work in parallel: the engine owner would implement generation and pathfinding, while the application owner would build the config reader, writer, and display against a stub. Integration then connected the real engine to the app.

During implementation, the team clarified the wall-bit and coordinate conventions, adjusted the app to match the generator API, and added error handling and interaction features. Update this summary with your actual timeline and any changes your team made.

### Retrospective

The shared interface made it possible to develop the application and generator separately. Testing with a stub helped expose integration mismatches early.

One improvement would be to agree on and test the complete API and file format earlier, then run the analyzer regularly while developing both maze modes. Replace or expand these points to reflect your team’s actual experience.

## Resources

- [Python documentation: `random`](https://docs.python.org/3/library/random.html) — seeded pseudo-random generation.
- [Python documentation: `collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque) — queue used for breadth-first search.
- [Python documentation: `venv`](https://docs.python.org/3/library/venv.html) — virtual environments.
- [Python Packaging User Guide](https://packaging.python.org/) — building and installing Python packages.
- The project-provided `maze_analyzer.py` — checks maze output and reports mode-specific properties.

### Use of AI

An AI assistant was used as a learning and development aid. It helped diagnose integration errors, suggested tests, and assisted with drafting documentation.

## License

See `LICENSE.md` for the project’s reuse and distribution terms.
