import maze as m

"""
Idea: I have a list of all opening walls. 
create path class -> in mem hold movement
function loop through list and return list of tuple for axis only one can be on.

"""



class Path:
    def __init__(self) -> None:
        self.path_walked: str = ""
        self.path_walked_coord: list[tuple[int, int]] = []
        self.path_hex: int = 0

    # FOR ORIENTATION PURPOSE:
    # N: (0, -1)
    # E: (1, 0)
    # S: (0, 1)
    # W: (-1, 0)

    def path(self):
        return self.path_walked_coord

def path_finder(entry: tuple(int), exit: tuple(int), maze: list[list[list[int]]]) -> list[str]:
