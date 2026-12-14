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

    print(config)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
