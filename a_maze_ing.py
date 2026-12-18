"""Command-line app for generating and displaying a maze."""

import os
import sys
import time

from mazegen.generator import MazeGenerator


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


def print_ascii_maze(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_: tuple[int, int],
    blocked: set[tuple[int, int]],
    solution: str,
    show_path: bool = True,
    wall_colour: str = "",
) -> None:
    """Display the maze, colouring walls but not cell markers."""
    height = len(grid)
    width = len(grid[0])
    path = solution_cells(entry, solution) if show_path else set()
    reset = "\033[0m"

    for y in range(height):
        top = f"{wall_colour}+{reset}"
        for x in range(width):
            if grid[y][x] & 1:
                top += f"{wall_colour}---+{reset}"
            else:
                top += f"   {wall_colour}+{reset}"
        print(top)

        if grid[y][0] & 8:
            middle = f"{wall_colour}|{reset}"
        else:
            middle = " "

        for x in range(width):
            position = (x, y)

            if position == entry:
                marker = "S"
            elif position == exit_:
                marker = "E"
            elif position in blocked:
                marker = "#"
            elif position in path:
                marker = "*"
            else:
                marker = " "

            middle += f" {marker} "

            if grid[y][x] & 2:
                middle += f"{wall_colour}|{reset}"
            else:
                middle += " "

        print(middle)

    bottom = f"{wall_colour}+{reset}"
    for x in range(width):
        if grid[height - 1][x] & 4:
            bottom += f"{wall_colour}---+{reset}"
        else:
            bottom += f"   {wall_colour}+{reset}"
    print(bottom)


def clear_terminal() -> None:
    """Clear the terminal before drawing an animation frame."""
    os.system("cls" if os.name == "nt" else "clear")


def animate_solution(
    grid: list[list[int]],
    entry: tuple[int, int],
    exit_: tuple[int, int],
    blocked: set[tuple[int, int]],
    solution: str,
    wall_colour: str = "",
) -> None:
    """Animate the solution path one step at a time."""
    for step in range(len(solution) + 1):
        clear_terminal()
        print_ascii_maze(
            grid,
            entry,
            exit_,
            blocked,
            solution[:step],
            show_path=True,
            wall_colour=wall_colour,
        )
        time.sleep(0.15)


def valid_grid(
    grid: list[list[int]],
    width: int,
    height: int,
) -> bool:
    """Check that the grid dimensions and wall values are valid."""
    if len(grid) != height or any(len(row) != width for row in grid):
        return False

    return all(
        isinstance(walls, int) and 0 <= walls <= 15
        for row in grid
        for walls in row
    )


def main() -> int:
    """Run the app and return an exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1

    try:
        config = read_config(sys.argv[1])
    except (OSError, ValueError) as error:
        print(f"Error reading config: {error}", file=sys.stderr)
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

    if not config["OUTPUT_FILE"].strip():
        print("Error: OUTPUT_FILE cannot be empty.", file=sys.stderr)
        return 1

    try:
        width = int(config["WIDTH"])
        height = int(config["HEIGHT"])
    except ValueError:
        print("Error: WIDTH and HEIGHT must be integers.", file=sys.stderr)
        return 1

    if width <= 0 or height <= 0:
        print("Error: WIDTH and HEIGHT must be greater than zero.",
              file=sys.stderr)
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

    perfect_text = config["PERFECT"].lower()
    if perfect_text not in {"true", "false"}:
        print("Error: PERFECT must be True or False.", file=sys.stderr)
        return 1
    perfect = perfect_text == "true"

    seed: int | None = None
    if "SEED" in config:
        try:
            seed = int(config["SEED"])
        except ValueError:
            print("Error: SEED must be an integer.", file=sys.stderr)
            return 1

    try:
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
    except (ValueError, RuntimeError) as error:
        print(f"Error generating maze: {error}", file=sys.stderr)
        return 1

    if not valid_grid(grid, width, height):
        print("Error: generator returned an invalid grid.", file=sys.stderr)
        return 1

    try:
        write_maze(config["OUTPUT_FILE"], grid, entry, exit_, solution)
    except OSError as error:
        print(f"Error writing maze file: {error}", file=sys.stderr)
        return 1

    wall_colour = ""
    animate_solution(grid, entry, exit_, blocked, solution, wall_colour)

    show_path = True
    while True:
        clear_terminal()
        print_ascii_maze(
            grid,
            entry,
            exit_,
            blocked,
            solution,
            show_path,
            wall_colour,
        )

        try:
            command = input(
                "Press p to toggle path, r to regenerate, "
                "c to change colour, q to quit: "
            ).strip().lower()
        except EOFError:
            break

        if command == "p":
            show_path = not show_path
        elif command == "r":
            if seed is not None:
                seed += 1

            try:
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
            except (ValueError, RuntimeError) as error:
                print(f"Error regenerating maze: {error}", file=sys.stderr)
                return 1

            if not valid_grid(grid, width, height):
                print(
                    "Error: generator returned an invalid grid.",
                    file=sys.stderr,
                )
                return 1

            try:
                write_maze(
                    config["OUTPUT_FILE"],
                    grid,
                    entry,
                    exit_,
                    solution,
                )
            except OSError as error:
                print(f"Error writing maze file: {error}", file=sys.stderr)
                return 1

            animate_solution(
                grid,
                entry,
                exit_,
                blocked,
                solution,
                wall_colour,
            )
        elif command == "c":
            print("1 red, 2 blue, 3 green, 4 cyan, 5 default")
            try:
                colour = input("Choose colour: ").strip()
            except EOFError:
                break

            wall_colour = {
                "1": "\033[31m",
                "2": "\033[34m",
                "3": "\033[32m",
                "4": "\033[36m",
            }.get(colour, "")
        elif command == "q":
            break
        else:
            print("Unknown command. Use p, r, c, or q.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
