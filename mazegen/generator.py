"""MazeGenerator: builds a maze as a grid of cells with linked walls."""

import random
import sys
from collections import deque
from typing import Optional

UNSET = 2
PATTERN = [
    "X...XXX",
    "X.....X",
    "XXX.XXX",
    "..X.X..",
    "..X.XXX",
]


class MazeGenerator:
    """Generate a maze, perfect or not, with the 42 pattern."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: tuple[int, int],
        exit: tuple[int, int],
        perfect: bool = True,
        seed: Optional[int] = None,
    ) -> None:
        """Store the parameters and prepare an empty grid.

        Args:
            width: Number of columns.
            height: Number of rows.
            entry: Entry cell as (x, y).
            exit: Exit cell as (x, y).
            perfect: True for a perfect maze, False for a loop maze.
            seed: Seed for reproducible mazes, None for random.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit
        self.perfect = perfect
        self.rng = random.Random(seed)
        self.matrix: list[list[list[list[int]]]] = []
        self.gridtor: list[list[int]] = []
        self.horm = ""

    def pattern_cells(self) -> set[tuple[int, int]]:
        """Return the 42 cells as (x, y), or an empty set if it doesn't fit."""
        top = (self.height - len(PATTERN)) // 2
        left = (self.width - len(PATTERN[0])) // 2
        if top < 1 or left < 1:
            return set()
        return {(left + j, top + i)
                for i, row in enumerate(PATTERN)
                for j, mark in enumerate(row) if mark == "X"}

    def generate(self) -> None:
        """Build a new maze in self.matrix."""
        sys.setrecursionlimit(max(1000, self.width * self.height + 100))
        start = UNSET if not self.perfect else 1
        self.matrix = [
            [[[start] for _ in range(4)] for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.gridtor = [[1] * self.width for _ in range(self.height)]
        self.horm = ""
        self.conNSEW()
        self.setbord()
        if self.perfect:
            ex, ey = self.entry
            xx, xy = self.exit
            self.recursivepen(ey, ex, xy, xx, "")
        else:
            self.gridfil()

    # --- grid setup ---------------------------------------------------

    def conNSEW(self) -> None:
        """Link each shared wall between neighbouring cells."""
        for x in range(self.height):
            for y in range(self.width):
                if y < self.width - 1:
                    self.matrix[x][y][1] = self.matrix[x][y + 1][3]
                if x < self.height - 1:
                    self.matrix[x][y][2] = self.matrix[x + 1][y][0]

    def setbord(self) -> None:
        """Close the outer border and place the 42."""
        for x in range(self.height):
            self.matrix[x][0][3][0] = 1
            self.matrix[x][self.width - 1][1][0] = 1
        for y in range(self.width):
            self.matrix[0][y][0][0] = 1
            self.matrix[self.height - 1][y][2][0] = 1
        self.set42()

    def set42(self) -> None:
        """Close and unlink the 42 cells, and mark them as used."""
        top = (self.height - len(PATTERN)) // 2
        left = (self.width - len(PATTERN[0])) // 2
        if top < 1 or left < 1:
            print("Error: maze too small for the 42 pattern, leaving it out")
            return
        for i, row in enumerate(PATTERN):
            for j, mark in enumerate(row):
                if mark == "X":
                    cell = self.matrix[top + i][left + j]
                    self.gridtor[top + i][left + j] = 0
                    for d in range(4):
                        cell[d][0] = 1
                        cell[d] = [1]

    # --- PERFECT=True -------------------------------------------------

    def recursivepen(self, a: int, b: int, ax: int, bx: int,
                     tram: str) -> None:
        """Carve a perfect maze from cell (a, b) by recursion.

        Args:
            a: Row of the current cell.
            b: Column of the current cell.
            ax: Row of the exit.
            bx: Column of the exit.
            tram: Moves taken from the entry to this cell.
        """
        path = [0, 1, 2, 3]
        self.gridtor[a][b] = 0
        while path:
            z = self.rng.choice(path)
            if z == 2 and a + 1 < self.height and self.gridtor[a + 1][b]:
                self.recursivepen(a + 1, b, ax, bx, tram + str(z))
                self.matrix[a][b][z][0] = 0
            if z == 3 and b - 1 >= 0 and self.gridtor[a][b - 1]:
                self.recursivepen(a, b - 1, ax, bx, tram + str(z))
                self.matrix[a][b][z][0] = 0
            if z == 0 and a - 1 >= 0 and self.gridtor[a - 1][b]:
                self.recursivepen(a - 1, b, ax, bx, tram + str(z))
                self.matrix[a][b][z][0] = 0
            if z == 1 and b + 1 < self.width and self.gridtor[a][b + 1]:
                self.recursivepen(a, b + 1, ax, bx, tram + str(z))
                self.matrix[a][b][z][0] = 0
            path.remove(z)
        if ax == a and bx == b:
            self.horm = tram

    # --- PERFECT=False ------------------------------------------------

    def gridfil(self) -> None:
        """Go row by row and fill every cell with numrec."""
        for a in range(self.height):
            for b in range(self.width):
                self.numrec(self.matrix[a][b])

    def numrec(self, cell: list[list[int]]) -> None:
        """Give one cell at least 2 holes and at least 1 wall.

        Args:
            cell: The 4 linked walls of the cell (N, E, S, W).
        """
        g = 0
        d = 0
        while d < 4:
            unsetval = []
            cellcop = [wall[0] for wall in cell]
            if cellcop.count(1) == 3:
                unlinked = sys.getrefcount(self.matrix[0][0][0])
                closed = [z for z in range(4)
                          if cellcop[z] == 1
                          and sys.getrefcount(cell[z]) > unlinked]
                if not closed:
                    for z in range(4):
                        if cellcop[z] == UNSET:
                            cell[z][0] = 0
                    return
                pick = self.rng.choice(closed)
                cellcop[pick] = 0
                unsetval.append(pick)
                g = 1
            sett = g
            for z in range(4):
                if cellcop[z] == UNSET:
                    unsetval.append(z)
            for u in unsetval:
                cellcop[u] = self.rng.randint(0, 1)
                if cellcop[u] == 0:
                    sett = 1
            d += 1
            if (UNSET not in cellcop and cellcop.count(0) >= 2
                    and 1 in cellcop and sett == 1):
                for u in unsetval:
                    cell[u][0] = cellcop[u]
            elif unsetval:
                d = unsetval[0]

    def tram_to_letters(self, tram: str) -> str:
        """Translate a route of direction digits into N/E/S/W letters.

        Args:
            tram: Route as digits, 0 = N, 1 = E, 2 = S, 3 = W.

        Returns:
            The same route as letters, e.g. "1122" -> "EESS".
        """
        letters = "NESW"
        return "".join(letters[int(digit)] for digit in tram)

    # --- output -------------------------------------------------------

    def solve(self) -> str:
        """Return the shortest path from entry to exit as N/E/S/W.

        Breadth-first search: cells are visited in order of their
        distance from the entry, moving only through open walls, so the
        first time the exit is reached it is along a shortest route.

        Returns:
            The route as letters, e.g. "EESSW".

        Raises:
            ValueError: If the exit can't be reached from the entry.
        """
        letters = "NESW"
        moves = [(-1, 0), (0, 1), (1, 0), (0, -1)]
        start = (self.entry[1], self.entry[0])
        goal = (self.exit[1], self.exit[0])
        visited = [[False] * self.width for _ in range(self.height)]
        route = [[""] * self.width for _ in range(self.height)]
        queue: deque[tuple[int, int]] = deque([start])
        visited[start[0]][start[1]] = True
        while queue:
            a, b = queue.popleft()
            if (a, b) == goal:
                return route[a][b]
            for z in range(4):
                na, nb = a + moves[z][0], b + moves[z][1]
                if (self.matrix[a][b][z][0] == 0
                        and 0 <= na < self.height and 0 <= nb < self.width
                        and not visited[na][nb]):
                    visited[na][nb] = True
                    route[na][nb] = route[a][b] + letters[z]
                    queue.append((na, nb))
        raise ValueError("the exit can't be reached from the entry")

    def to_hex(self) -> list[str]:
        """Return one string of hex digits per row of the maze.

        Each cell is one digit: bit 0 = N, 1 = E, 2 = S, 3 = W,
        and a closed wall sets its bit to 1.

        Returns:
            One string per row, e.g. ["9515", "AA3A", ...].
        """
        rows = []
        for row in self.matrix:
            line = ""
            for cell in row:
                value = 0
                for d in range(4):
                    if cell[d][0] == 1:
                        value += 1 << d
                line += "0123456789ABCDEF"[value]
            rows.append(line)
        return rows
