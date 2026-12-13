"""Entry point: python3 a_maze_ing.py config.txt"""

import sys

from display import MazeDisplay
from mazegen import MazeGenerator
from parsing import ConfigError, load_config


def write_output(maze: MazeGenerator, filename: str) -> None:
    """Write the hex grid, an empty line, entry, exit and path.

    Args:
        maze: A generated maze.
        filename: Name of the output file.

    Raises:
        OSError: If the file can't be written.
    """
    lines = maze.to_hex()
    lines.append("")
    lines.append(f"{maze.entry[0]},{maze.entry[1]}")
    lines.append(f"{maze.exit[0]},{maze.exit[1]}")
    lines.append(maze.solve())
    with open(filename, "w", encoding="utf-8") as file:
        file.write("\n".join(lines) + "\n")


def main() -> None:
    """Read the config, build the maze, write it and show it."""
    if len(sys.argv) != 2:
        print("Usage: python3 a_maze_ing.py config.txt")
        sys.exit(1)
    try:
        config = load_config(sys.argv[1])
        maze = MazeGenerator(
            config.WIDTH,
            config.HEIGHT,
            config.ENTRY,
            config.EXIT,
            config.PERFECT,
            config.SEED,
        )
        maze.generate()
        write_output(maze, config.OUTPUT_FILE)
    except ConfigError as err:
        print(f"Error: {err}")
        sys.exit(1)
    except OSError as err:
        print(f"Error: can't write the output file: {err}")
        sys.exit(1)
    except (RecursionError, MemoryError, ValueError) as err:
        print(f"Error: can't generate the maze: {err}")
        sys.exit(1)

    def save() -> None:
        """Write the current maze to the configured output file."""
        try:
            write_output(maze, config.OUTPUT_FILE)
        except OSError as err:
            print(f"Error: can't write the output file: {err}")

    MazeDisplay(maze, save).run()


if __name__ == "__main__":
    main()
