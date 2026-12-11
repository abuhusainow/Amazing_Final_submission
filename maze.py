class Cell:
    def __init__(
            self,
            cell_lst: list[int] = [0, 0, 0, 0],
            ) -> None:
        self.cell_lst = cell_lst
        self.wall_val = self.wall_int_gen(self.cell_lst)  # 15
        self.open_walls_val = self.wall_openings(self.wall_val)  # 15
        self.open_cell_lst = self.wall_bits_gen(
                                    self.open_walls_val)  # [0, 0, 0, 0]
        self.visited = False

    def wall_int_gen(self, lst: list[int]) -> int:
        bits_int: list[int] = [8, 4, 2, 1]
        ret: int = 0
        for i in range(len(lst)):
            if lst[i]:
                ret += bits_int[i]
        return ret

    def wall_openings(self, val: int) -> int:
        # XOR: ^. and 15 has the following bits [1, 1, 1, 1]
        # so if x = 8 [1, 0, 0, 0] then 8 ^ 15
        # => [1, 0, 0 , 0] ^[1, 1, 1, 1] = [0, 1, 1, 1]
        # so the bits are flipped and we now which walls are open
        flipped: int = (val ^ 15)
        return flipped

    def wall_bits_gen(self, val: int) -> list[int]:
        bits_int: list[int] = [8, 4, 2, 1]
        ret: list[int] = []

        for bit in bits_int:
            if val - bit >= 0:
                val -= bit
                ret.append(1)
            else:
                ret.append(0)
        return ret


test = Cell([1, 0, 0, 0])
print("Cell_list: ", test.cell_lst)
print("Cell_wall_val: ", test.wall_val)
print("Cell_Open_walls: ", test.open_walls_val)
print("Cell_Flipepd_list: ", test.open_cell_lst)

class Mazegenerator:
    pass
