import sys


class Cell():
    def __init__(self, lst: list[int]) -> None:
        self.border: list[int] = lst

    def print_maze(border: list[int]) -> None:
        symbols = ["──", "|", " ", "S", "X"]
        cell1 = [1, 1, 0, 1]
        cell2 = [1, 1, 0, 1]

        lst = [cell1, cell2]
        for i in range(3):
            for elem in lst:
                if elem[0] == 1:
                    print(symbols[i], end=" ")
            print()
            for elem in lst:
                if elem[1] == 1:
                    print(symbols[1], end="")
                    print(symbols[2], end="")
                    if elem[2] == 1:
                        print(symbols[1], end="")
            print()
            for elem in lst:
                if elem[3] == 1:
                    print(symbols[0], end="")

cell = Cell([1,2,3,4])

cell.print_maze()