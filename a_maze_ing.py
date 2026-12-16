"""Command-line app for generating and displaying a maze."""

import sys
from MAZE_GENERATOR import MazeGenerator


def read_config(path: str) -> dict[str, str]:
    """Read config entries into a dictionary."""
    values: dict[str, str] = {}

    with open(path, encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue

            key, value = line.split("=", maxsplit=1)
            values[key.strip()] = value.strip()

    return values


def parse_coordinates(value: str) -> tuple[int, int]:
    """Parse coordinates written as x,y."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError("Coordinates must use x,y format.")

    try:
        x = int(parts[0].strip())
        y = int(parts[1].strip())
    except ValueError as error:
        raise ValueError("Coordinates must be integers.") from error

    return x, y


def write_maze(
    path: str,
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_: tuple[int, int],
    solution: str,
) -> None:
    """Write the maze grid, coordinates, and solution path."""
    with open(path, "w", encoding="utf-8", newline="\n") as output:
        for row in grid:
            output.write("".join(format(walls, "X") for walls in row) + "\n")

        output.write("\n")
        output.write(f"{entry[0]},{entry[1]}\n")
        output.write(f"{exit_[0]},{exit_[1]}\n")
        output.write(solution + "\n")


def print_ascii_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_: tuple[int, int],
    blocked: set[tuple[int, int]],
    solution: str,
    show_path: bool = True,
) -> None:
    """Display walls and highlight the shortest path with '*'."""
    height = len(grid)
    width = len(grid[0])
    path = solution_cells(entry, solution) if show_path else set()

    for y in range(height):
        top = "+"
        for x in range(width):
            top += "---+" if grid[y][x] & 1 else "   +"
        print(top)

        middle = "|" if grid[y][0] & 8 else " "
        for x in range(width):
            if (x, y) == entry:
                marker = "S"
            elif (x, y) == exit_:
                marker = "E"
            elif (x, y) in blocked:
                marker = "#"
            elif (x, y) in path:
                marker = "*"
            else:
                marker = " "
            middle += f" {marker} "
            middle += "|" if grid[y][x] & 2 else " "
        print(middle)

    bottom = "+"
    for x in range(width):
        bottom += "---+" if grid[height - 1][x] & 4 else "   +"
    print(bottom)


def solution_cells(
    entry: tuple[int, int],
    solution: str,
) -> set[tuple[int, int]]:
    """Convert a direction string into its (x, y) positions."""
    x, y = entry
    cells = {(x, y)}

    for direction in solution:
        if direction == "N":
            y -= 1
        elif direction == "E":
            x += 1
        elif direction == "S":
            y += 1
        elif direction == "W":
            x -= 1
        else:
            raise ValueError(f"Invalid solution direction: {direction}")

        cells.add((x, y))

    return cells


def main() -> int:
    """Run the app and return an exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1

    config_path = sys.argv[1]
    try:
        config = read_config(config_path)
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    required_keys = {
        "WIDTH",
        "HEIGHT",
        "ENTRY",
        "EXIT",
        "OUTPUT_FILE",
        "PERFECT",
    }
    missing_keys = required_keys - config.keys()

    if missing_keys:
        missing = ", ".join(sorted(missing_keys))
        print(f"Error: missing required config keys: {missing}",
              file=sys.stderr)
        return 1

    try:
        width = int(config["WIDTH"])
        height = int(config["HEIGHT"])
    except ValueError:
        print("Error: WIDTH and HEIGHT must be integers.", file=sys.stderr)
        return 1

    if width <= 0 or height <= 0:
        print(
            "Error: WIDTH and HEIGHT must be greater than zero.",
            file=sys.stderr,
        )
        return 1

    try:
        entry = parse_coordinates(config["ENTRY"])
        exit_ = parse_coordinates(config["EXIT"])
    except ValueError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    for name, (x, y) in (("ENTRY", entry), ("EXIT", exit_)):
        if not (0 <= x < width and 0 <= y < height):
            print(f"Error: {name} is outside the maze bounds.",
                  file=sys.stderr)
            return 1

    if entry == exit_:
        print("Error: ENTRY and EXIT must be different.", file=sys.stderr)
        return 1

    if config["PERFECT"].lower() not in ("true", "false"):
        print("Error: PERFECT must be True or False.", file=sys.stderr)
        return 1

    perfect = config["PERFECT"].lower() == "true"

    seed = None
    if "SEED" in config:
        try:
            seed = int(config["SEED"])
        except ValueError:
            print("Error: SEED must be an integer.", file=sys.stderr)
            return 1

    generator = MazeGenerator(
        width=width,
        height=height,
        seed=seed,
        perfect=perfect,
        entry=entry,
        exit_=exit_,
    )
    generator.generate()

    grid = generator.get_grid()
    solution = generator.get_solution()
    blocked = generator.get_42_cells()

    write_maze(config["OUTPUT_FILE"], grid, entry, exit_, solution)

    show_path = True

    while True:
        print_ascii_maze(
            grid,
            entry,
            exit_,
            blocked,
            solution,
            show_path,
        )

        command = input("Press p to toggle path, q to quit: ").strip().lower()

        if command == "p":
            show_path = not show_path
        elif command == "q":
            break

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
