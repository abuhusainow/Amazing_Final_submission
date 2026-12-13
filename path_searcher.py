from maze import maze
from cell import Cell

"""
Idea: I have a list of all opening walls. 
create path class -> in mem hold movement
function loop through list and return list of tuple for axis only one can be on.

"""

# THINKING PAD:
"""
c1 = [0,1,0,0] - 4 -> meaning right side open
when c1 moves to c2 -> then c1 -= 4 => 0 now.
c1 before moving checks, does my neighbor on top have an opening?
no, then deduct else move and deduct mine.

---> Process:
c1 move to c2 -> close opening
neighbor check 
c2 update opening if one or more of the neighbors have closed
c2 move if possible
else set all openings zero -> 
MEANING: Dead end.

---> Process for Path Class:
-> move if openings > 0. 
if openings <0 then deadend

--> list[Path Class]
- if one of the paths meet the an deadend than they are removed
- add new paths if cell has multiple openings. 
- c2 inherits path value from c1.

"""


def get_cell(pos: tuple[int, int]) -> Cell:
    return maze[pos[0]][pos[1]]


class Path:
    """
    If a cell has multiple openings and therefor the path must split,
    we pass on
    the path_walked until that cell before moving on with a new path instance.
    """
    def __init__(
            self,
            entry: tuple[int, int],
            path_walked_coord: list[tuple[int, int]] = []) -> None:
        self._pos = entry
        self.path_walked: str = ""
        self.path_walked_coord: list[tuple[int, int]] = path_walked_coord
        self.path_hex: int = 0

    # FOR ORIENTATION PURPOSE:
    # Tuple(y, x) -> Row to Col.
    # N: (-1, 0)
    # E: (0, 1)
    # S: (1, 0)
    # W: (0, -1)

    @property
    def get_path(self):
        return self.path_walked_coord

    def _check_neighbor(self, cell_pos: tuple[int, int]) -> bool:
        cell = get_cell(cell_pos)
        if cell.open_cell_val:
            return True
        else:
            return False

    def move(self) -> None:
        cell = get_cell(self._pos)
        bit_lst = [8, 4, 2, 1]

        if cell.open_cell_val > 8:  # 9
            self._check_neighbor()


path_lst: list[Path] = []


test = Path()

print(test._check_neighbor((0, 0)))


# def path_finder(entry: tuple(int), exit: tuple(int), maze: list[list[list[int]]]) -> list[str]:
