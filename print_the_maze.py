import sys


class Cell():
    def __init__(self, lst: list[int]) -> None:
        self.border: list[int] = lst

    def print_maze(border: list[int]) -> None:
        symbols = ["|", "──", "|", "──"]
        cell1 = [0,1,0,1]
        cell2 = [1,1,0,1]

        for i in range(4):
            