from cell import Cell

# Each cell is [N, E, S, W] (bit 0 = N, bit 1 = E, bit 2 = S, bit 3 = W)
entry: tuple[int, int] = (0, 0)
exit_pos: tuple[int, int] = (4, 4)
path: str = "SSENENEESSSS"

maze_start: list[list[list[int]]] = [
    [[1, 0, 0, 1], [1, 1, 1, 0], [1, 0, 0, 1], [1, 0, 1, 0], [1, 1, 0, 0]],
    [[0, 1, 0, 1], [1, 0, 0, 1], [0, 1, 1, 0], [1, 1, 0, 1], [0, 1, 0, 1]],
    [[0, 0, 1, 1], [0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 0, 1]],
    [[1, 0, 0, 1], [1, 0, 1, 0], [0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 0, 0]],
    [[0, 0, 1, 1], [1, 0, 1, 0], [1, 0, 1, 0], [0, 1, 1, 0], [0, 1, 1, 1]],
]

maze = []
for row in maze_start:
    maze_row = []
    for col in row:
        maze_row.append(Cell(col))
    maze.append(maze_row)


if __name__ == "__main__":
    print(maze[2][1].cell_lst)
