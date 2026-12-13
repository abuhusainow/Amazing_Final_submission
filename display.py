"""Terminal ASCII display of a maze, with user interactions."""

from typing import Callable

from mazegen import MazeGenerator

RESET = "\033[0m"
COLOURS = [
    ("white", "\033[37m"),
    ("red", "\033[31m"),
    ("green", "\033[32m"),
    ("yellow", "\033[33m"),
    ("blue", "\033[34m"),
    ("magenta", "\033[35m"),
    ("cyan", "\033[36m"),
]
ENTRY_COLOUR = "\033[1;32m"
EXIT_COLOUR = "\033[1;31m"
PATH_COLOUR = "\033[1;33m"
STEPS = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}


class MazeDisplay:
    """Draw a maze in the terminal and react to the user's choices."""

    def __init__(self, maze: MazeGenerator,
                 on_regenerate: Callable[[], None]) -> None:
        """Prepare the display.

        Args:
            maze: The generated maze to show.
            on_regenerate: Called after each new maze, e.g. to rewrite
                the output file.
        """
        self.maze = maze
        self.on_regenerate = on_regenerate
        self.show_path = False
        self.wall_colour = 0
        self.pattern_colour = 5

    def path_cells(self) -> set[tuple[int, int]]:
        """Return the cells on the shortest path as (row, col)."""
        row, col = self.maze.entry[1], self.maze.entry[0]
        cells = {(row, col)}
        for letter in self.maze.solve():
            row += STEPS[letter][0]
            col += STEPS[letter][1]
            cells.add((row, col))
        return cells

    def cell_body(self, row: int, col: int,
                  path: set[tuple[int, int]],
                  pattern: set[tuple[int, int]]) -> str:
        """Return the 3 characters drawn inside one cell."""
        if (col, row) == self.maze.entry:
            return ENTRY_COLOUR + " S " + RESET
        if (col, row) == self.maze.exit:
            return EXIT_COLOUR + " E " + RESET
        if (col, row) in pattern:
            return COLOURS[self.pattern_colour][1] + "###" + RESET
        if (row, col) in path:
            return PATH_COLOUR + " * " + RESET
        return "   "

    def render(self) -> str:
        """Return the whole maze as coloured ASCII text."""
        wall = COLOURS[self.wall_colour][1]
        matrix = self.maze.matrix
        path = self.path_cells() if self.show_path else set()
        pattern = self.maze.pattern_cells()
        lines = []
        for row in range(self.maze.height):
            top = ""
            middle = ""
            for col in range(self.maze.width):
                cell = matrix[row][col]
                top += wall + "+" + ("---" if cell[0][0] else "   ")
                middle += wall + ("|" if cell[3][0] else " ") + RESET
                middle += self.cell_body(row, col, path, pattern)
            lines.append(top + "+" + RESET)
            last = matrix[row][self.maze.width - 1]
            lines.append(middle + wall + ("|" if last[1][0] else " ")
                         + RESET)
        bottom = ""
        for col in range(self.maze.width):
            cell = matrix[self.maze.height - 1][col]
            bottom += wall + "+" + ("---" if cell[2][0] else "   ")
        lines.append(bottom + "+" + RESET)
        return "\n".join(lines)

    def run(self) -> None:
        """Show the maze and the menu until the user quits."""
        while True:
            print("\033[2J\033[H", end="")
            print(self.render())
            if not self.maze.pattern_cells():
                print("(maze too small for the 42 pattern, left out)")
            print("S = entry, E = exit, * = shortest path, ### = 42")
            print("1: new maze   2: show/hide path   3: wall colour   "
                  "4: 42 colour   5: quit")
            try:
                choice = input("> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if choice == "1":
                self.maze.generate()
                self.on_regenerate()
            elif choice == "2":
                self.show_path = not self.show_path
            elif choice == "3":
                self.wall_colour = (self.wall_colour + 1) % len(COLOURS)
            elif choice == "4":
                self.pattern_colour = ((self.pattern_colour + 1)
                                       % len(COLOURS))
            elif choice == "5":
                return
