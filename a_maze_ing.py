"""Command-line app for generating and displaying a maze."""

import sys


def main() -> int:
    """Run the app and return an exit status."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt", file=sys.stderr)
        return 1

    config_path = sys.argv[1]
    # Next: parse config_path, generate the maze, write output, display it.
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
