from enum import Enum
import random


class Wall(Enum):
    CLOSED = True
    OPEN = False


class Cell:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col

        self.north = Wall.CLOSED
        self.east = Wall.CLOSED
        self.south = Wall.CLOSED
        self.west = Wall.CLOSED

        self.is_blocked = False  # 42 in the middle
        self.is_corner = False


class MazeGenerator:
    def __init__(self, width: int, height: int, entry: tuple[int, int],
                 exit_: tuple[int, int], perfect: bool, seed: int):
        if width <= 0 or height <= 0:
            raise ValueError("Maze dimensions must be greater than zero.")

        self.width = width
        self.height = height
        self.seed = seed
        self.perfect = perfect
        self.entry = entry
        self.exit_position = exit_

        self.maze: list[list[Cell]] = self.initialize_maze()
        self.mark_corners()
        self.mark_42()
        self.validate_entry_exit()

    def initialize_maze(self) -> list[list[Cell]]:
        """Create a two-dimensional grid of cells."""
        maze = []

        for row in range(self.height):
            maze_row = []

            for col in range(self.width):
                cell = Cell(row, col)  # [y][x]
                maze_row.append(cell)

            maze.append(maze_row)
        return maze

    def mark_corners(self):
        self.maze[0][0].is_corner = True
        self.maze[0][self.width - 1].is_corner = True
        self.maze[self.height - 1][0].is_corner = True
        self.maze[self.height - 1][self.width - 1].is_corner = True

    def mark_42(self):
        pattern = [
            "#...###",
            "#.....#",
            "###.###",
            "..#.#..",
            "..#.###"]

        pattern_height = len(pattern)
        pattern_width = len(pattern[0])

        start_row = (self.height - pattern_height) // 2
        start_col = (self.width - pattern_width) // 2
        for row in range(pattern_height):
            for col in range(pattern_width):
                if pattern[row][col] == "#":
                    maze_row = start_row + row
                    maze_col = start_col + col

                    self.maze[maze_row][maze_col].is_blocked = True

    def validate_entry_exit(self):
        entry_x, entry_y = self.entry
        if self.maze[entry_y][entry_x].is_blocked:
            raise ValueError("Entry cannot be inside the 42 pattern")

        exit_x, exit_y = self.exit_position
        if self.maze[exit_y][exit_x].is_blocked:
            raise ValueError("Exit cannot be inside the 42 pattern")

        #  The function also needs to verify
        #  whether the coordinates are inside the maze!

    def get_grid(self) -> list[list[int]]:
        maze_grid: list[list[int]] = []
        for row in self.maze:
            row_values: list[int] = []

            for cell in row:
                value = 0
                if cell.north == Wall.CLOSED:
                    value += 1
                if cell.east == Wall.CLOSED:
                    value += 2
                if cell.south == Wall.CLOSED:
                    value += 4
                if cell.west == Wall.CLOSED:
                    value += 8
                row_values.append(value)
            maze_grid.append(row_values)
        return maze_grid

    def get_42_cells(self) -> list[tuple[int, int]]:
        cells_42: list[tuple[int, int]] = []

        for row in self.maze:
            for cell in row:
                if cell.is_blocked:
                    cells_42.append((cell.row, cell.col))
        return cells_42

    def generate(self):
        """
        1. Find neighboring cells.
        2. Exclude those that have already been visited.
        3. If any remain, randomly select one and move to it.
        4. If none remain, backtrack.
        """
        entry_x, entry_y = self.entry
        current_cell: Cell = self.maze[entry_y][entry_x]

        # preserves the path by which we arrived here
        stack: list[Cell] = [current_cell]

        # It keeps track of all the cells we have already visited.
        visited_cells: set[Cell] = {current_cell}
        blocked_cells = self.count_blocked_cells()
        total_cells = self.width * self.height - blocked_cells

        while len(stack) > 0:
            # random selection of an adjacent cell
            neighbors: list[Cell] = self.get_neighbors(current_cell)

            unvisited_neighbors = [unvisited for unvisited in neighbors
                                   if unvisited not in visited_cells]

            #  When the list is empty, no random selection
            if unvisited_neighbors:
                neighbor = self.choose_random_neighbor(unvisited_neighbors)
                # randomly select a neighbor
                # open the wall
                # update the stack and visited_cells
                # change the current_cell
                stack.append(neighbor)
                visited_cells.add(neighbor)
                self.open_walls(current_cell, neighbor)
                current_cell = neighbor
            else:
                #  This occurs when a cell has no further unvisited neighbors.
                #  Remove the current cell from the stack,
                #  as there is nowhere left to go from it.
                #  If the stack is not empty, return to the last remaining cell
                stack.pop()  # remove last
                if stack:  # not empty
                    current_cell = stack[-1]  # we will go back using a stack

        if (len(visited_cells) != total_cells):
            raise RuntimeError("Not all accesible cells were visited.")

        # DEBUG
        print(f"ALL cells: {self.height * self.width}")
        print(f"Blocked cells: {blocked_cells}")
        print(f"Visited cells: {len(visited_cells)}")
        print(f"Expected cells: {total_cells}")

    def count_blocked_cells(self) -> int:
        blocked_cells = 0

        for row in range(self.height):
            for col in range(self.width):
                if self.maze[row][col].is_blocked:
                    blocked_cells += 1
        return blocked_cells

    def open_walls(self, current_cell: Cell, neighbor: Cell):
        if neighbor.row == current_cell.row - 1:
            current_cell.north = Wall.OPEN
            neighbor.south = Wall.OPEN
        elif neighbor.row == current_cell.row + 1:
            current_cell.south = Wall.OPEN
            neighbor.north = Wall.OPEN
        elif neighbor.col == current_cell.col - 1:
            current_cell.west = Wall.OPEN
            neighbor.east = Wall.OPEN
        elif neighbor.col == current_cell.col + 1:
            current_cell.east = Wall.OPEN
            neighbor.west = Wall.OPEN

    def choose_random_neighbor(self, neighbors: list[Cell]) -> Cell:
        neighbor = random.choice(neighbors)
        return neighbor

    def get_neighbors(self, current_cell: Cell) -> list[Cell]:
        neighbors: list[Cell] = []

        north_cell: Cell | None = self.check_north_direction(current_cell)
        if (north_cell is not None):
            neighbors.append(north_cell)

        south_cell: Cell | None = self.check_south_direction(current_cell)
        if (south_cell is not None):
            neighbors.append(south_cell)

        east_cell: Cell | None = self.check_east_direction(current_cell)
        if (east_cell is not None):
            neighbors.append(east_cell)

        west_cell: Cell | None = self.check_west_direction(current_cell)
        if (west_cell is not None):
            neighbors.append(west_cell)

        return neighbors

    def check_north_direction(self, current_cell: Cell) -> Cell | None:
        if (current_cell.row - 1 >= 0):
            neighbor: Cell = self.maze[current_cell.row - 1][current_cell.col]

            if not neighbor.is_blocked:
                return neighbor
        return None

    def check_south_direction(self, current_cell: Cell) -> Cell | None:
        if (current_cell.row + 1 < self.height):
            neighbor: Cell = self.maze[current_cell.row + 1][current_cell.col]

            if not neighbor.is_blocked:
                return neighbor
        return None

    def check_east_direction(self, current_cell: Cell) -> Cell | None:
        if (current_cell.col + 1 < self.width):
            neighbor: Cell = self.maze[current_cell.row][current_cell.col + 1]

            if not neighbor.is_blocked:
                return neighbor
        return None

    def check_west_direction(self, current_cell: Cell) -> Cell | None:
        if (current_cell.col - 1 >= 0):
            neighbor: Cell = self.maze[current_cell.row][current_cell.col - 1]

            if not neighbor.is_blocked:
                return neighbor
        return None

    def print_maze_debug(self):
        """prints the maze, just for verification"""
        for row in self.maze:
            for cell in row:
                if cell.is_corner:
                    print("C", end=" ")
                elif cell.is_blocked:
                    print("#", end=" ")
                else:
                    print(".", end=" ")
            print()


if __name__ == "__main__":
    generator = MazeGenerator(20, 18, 81, True, (0, 0), (7, 6))
    generator.print_maze_debug()
    generator.generate()
