

class Cell():
    def __init__(
            self, 
            walls: list[int],
            row: int,
            col: int
            ):
        #Order of List_walls: N,E,S,W
        self._walls: list[int] = walls
        self._walkable_paths: list[int] = []
        self._visited: bool = False
        # all the walls that MUST be blocked 
        self._blocked_walls: list[int] = []
        # BLOCKED Cells for 42
        self._blocked: bool = False
        self._row: int = row,


def path_finder(entry: tuple(int), exit: tuple(int), maze: list[list[list[int]]]) -> list[str]:
