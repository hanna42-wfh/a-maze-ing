*This project has been created as part of the 42 curriculum by mradkovi, hpiotrow.*

# A-Maze-ing

A Python maze generator with a command-line interface, ASCII display, and
hexadecimal maze output.

## Requirements

- Python 3.10 or later
- `make` (for the Makefile commands)

## Setup

From the project directory, create a virtual environment and install the
development tools:

```bash
make install
```

## Run

```bash
make run
```

Or provide a config file directly:

```bash
.venv/bin/python a_maze_ing.py config.txt
```

The app writes the generated maze to the filename specified by `OUTPUT_FILE`,
then displays it in the terminal.

## Configuration

The config file uses one `KEY=VALUE` pair per line. Lines beginning with `#`
are comments.

Example:

```text
WIDTH=20
HEIGHT=25
ENTRY=0,0
EXIT=19,24
OUTPUT_FILE=maze.txt
PERFECT=False
SEED=42
```

Required settings:

- `WIDTH`, `HEIGHT`: maze dimensions in cells
- `ENTRY`, `EXIT`: cell coordinates in `x,y` format
- `OUTPUT_FILE`: where to write the generated maze
- `PERFECT`: `True` or `False`
- `SEED`: optional integer used for reproducible random generation

Coordinates use `(x, y)`, with `(0, 0)` at the top-left. The grid is indexed
by row and column as `grid[y][x]`.

## Terminal controls

While the maze is displayed:

- `p`: show or hide the solution path
- `r`: generate another maze
- `c`: choose a wall colour
- `q`: quit

## Output format

The output file contains one hexadecimal digit per cell, one row per line.
Wall bits are `N=1`, `E=2`, `S=4`, and `W=8`; a set bit means the wall is
closed.

After the maze rows, the file contains a blank line followed by the entry
coordinates, exit coordinates, and solution path on separate lines.

## Reusable generator

The generator can also be imported from Python:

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

`get_grid()` returns rows of integer wall bitmasks. `get_solution()` returns
the path as `N`, `E`, `S`, and `W` letters. `get_42_cells()` returns the
blocked pattern cells as `(x, y)` coordinates.

The package metadata is in `pyproject.toml`. Build the package artifacts with:

```bash
.venv/bin/python -m build --outdir .
```

## Development checks

```bash
make test
make lint
```

See `LICENSE.md` for the license and reuse terms.
