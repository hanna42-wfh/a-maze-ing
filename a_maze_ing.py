"""Command-line app for generating and displaying a maze."""

import sys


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

    print(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
