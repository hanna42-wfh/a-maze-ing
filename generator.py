"""STUB of the maze generator.

Same public interface as the real generator, but it builds a fixed
serpentine (snake-shaped) maze instead of a random one. Replace the body
of generate() with the real algorithm; keep every name, parameter and
return type unchanged so the rest of the project keeps working.

Conventions (shared by everyone):
    * Coordinates are (x, y): x = column, y = row, origin top-left.
    * The grid is indexed grid[y][x].
    * North is y - 1, South is y + 1, East is x + 1, West is x - 1.
    * Each cell is an int; a bit set to 1 means that wall is CLOSED.
      N = 1, E = 2, S = 4, W = 8.
"""

import random
from collections import deque

DIRECTIONS: dict[str, tuple[int, int]] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}
WALL_BIT: dict[str, int] = {"N": 1, "E": 2, "S": 4, "W": 8}
OPPOSITE: dict[str, str] = {"N": "S", "E": "W", "S": "N", "W": "E"}


class MazeGenerator:
    """Generate a maze and expose its structure and a solution."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit_: tuple[int, int],
        perfect: bool = False,
        seed: int | None = None,
    ) -> None:
        """Store the parameters. Call generate() to build the maze.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Entry cell as (x, y).
            exit_: Exit cell as (x, y).
            perfect: True for a single path between entry and exit.
            seed: Seed for reproducible mazes (None = random).
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit_
        self.perfect = perfect
        self._rng = random.Random(seed)
        self._grid: list[list[int]] = []

    def generate(self, seed: int | None = None) -> None:
        """Build (or rebuild) the maze, optionally with a new seed."""
        if seed is not None:
            self._rng = random.Random(seed)
        # Start with every wall closed (15 = 1 + 2 + 4 + 8).
        self._grid = [[15] * self.width for _ in range(self.height)]
        # STUB: carve a serpentine path. Replace with the real algorithm.
        for y in range(self.height):
            for x in range(self.width - 1):
                self._open(x, y, "E")
            if y < self.height - 1:
                x = self.width - 1 if y % 2 == 0 else 0
                self._open(x, y, "S")

    def _open(self, x: int, y: int, direction: str) -> None:
        """Remove the wall on BOTH sides so neighbours stay coherent."""
        dx, dy = DIRECTIONS[direction]
        self._grid[y][x] &= ~WALL_BIT[direction]
        self._grid[y + dy][x + dx] &= ~WALL_BIT[OPPOSITE[direction]]

    def get_grid(self) -> list[list[int]]:
        """Return a copy of the grid: grid[y][x] is the wall bitmask."""
        return [row[:] for row in self._grid]

    def get_solution(self) -> str:
        """Return the shortest entry-to-exit path as letters N/E/S/W."""
        came_from: dict[tuple[int, int], tuple[tuple[int, int], str] | None]
        came_from = {self.entry: None}
        queue = deque([self.entry])
        while queue:
            x, y = queue.popleft()
            if (x, y) == self.exit:
                break
            for letter, (dx, dy) in DIRECTIONS.items():
                if self._grid[y][x] & WALL_BIT[letter]:
                    continue
                nxt = (x + dx, y + dy)
                if nxt not in came_from:
                    came_from[nxt] = ((x, y), letter)
                    queue.append(nxt)
        letters: list[str] = []
        node = self.exit
        while True:
            step = came_from[node]
            if step is None:
                break
            node, letter = step
            letters.append(letter)
        return "".join(reversed(letters))

    def get_42_cells(self) -> set[tuple[int, int]]:
        """Return the (x, y) cells forming the '42' (stub: none)."""
        return set()
