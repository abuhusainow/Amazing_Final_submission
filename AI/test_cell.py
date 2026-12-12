"""Comprehensive unit tests for the Cell class and maze integration."""

from __future__ import annotations

import unittest
from typing import Any

from cell import Cell
import maze


class TestCellBitmaskAndSync(unittest.TestCase):
    """Tests for 4-bit wall bitmask encoding and property synchronization."""

    def test_all_16_values(self) -> None:
        """Verify bitmask, [N, E, S, W], hex, and open properties for 0..15."""
        for val in range(16):
            expected_lst = [
                (val >> 0) & 1,
                (val >> 1) & 1,
                (val >> 2) & 1,
                (val >> 3) & 1,
            ]
            expected_open_val = val ^ 15
            expected_open_lst = [1 - bit for bit in expected_lst]
            expected_hex = format(val, "x")

            cell = Cell(expected_lst)
            self.assertEqual(cell.cell_val, val)
            self.assertEqual(cell.cell_lst, expected_lst)
            self.assertEqual(cell.open_cell_val, expected_open_val)
            self.assertEqual(cell.open_cell_lst, expected_open_lst)
            self.assertEqual(cell.hex_val, expected_hex)
            self.assertEqual(cell.to_hex(), expected_hex)
            self.assertEqual(Cell.from_int(val), cell)
            self.assertEqual(Cell.from_hex(expected_hex), cell)
            self.assertEqual(Cell.from_hex(expected_hex.upper()), cell)

    def test_direction_bit_positions(self) -> None:
        """Verify N=bit 0 (1), E=bit 1 (2), S=bit 2 (4), W=bit 3 (8)."""
        self.assertEqual(Cell([1, 0, 0, 0]).cell_val, 1)
        self.assertEqual(Cell([0, 1, 0, 0]).cell_val, 2)
        self.assertEqual(Cell([0, 0, 1, 0]).cell_val, 4)
        self.assertEqual(Cell([0, 0, 0, 1]).cell_val, 8)


class TestCellConstructionAndImmutability(unittest.TestCase):
    """Tests for default construction and defensive copying."""

    def test_default_construction(self) -> None:
        """Verify default constructor creates open cell with fresh state."""
        c1 = Cell()
        c2 = Cell()
        self.assertEqual(c1.cell_val, 0)
        self.assertEqual(c1.cell_lst, [0, 0, 0, 0])
        self.assertEqual(c1.open_cell_val, 15)
        self.assertEqual(c1.open_cell_lst, [1, 1, 1, 1])
        self.assertEqual(c1.hex_val, "0")

        c1.close_wall("N")
        self.assertEqual(c1.cell_val, 1)
        self.assertEqual(c2.cell_val, 0)

    def test_mutating_input_list_does_not_corrupt_cell(self) -> None:
        """Verify mutating the input list after init does not affect Cell."""
        walls = [1, 0, 1, 0]
        cell = Cell(walls)
        walls[0] = 0
        walls[1] = 1
        self.assertEqual(cell.cell_lst, [1, 0, 1, 0])
        self.assertEqual(cell.cell_val, 5)

    def test_mutating_returned_lists_does_not_corrupt_cell(self) -> None:
        """Verify mutating cell_lst or open_cell_lst getters has no effect."""
        cell = Cell([1, 0, 0, 1])
        closed_copy = cell.cell_lst
        closed_copy[1] = 1
        open_copy = cell.open_cell_lst
        open_copy[0] = 1

        self.assertEqual(cell.cell_lst, [1, 0, 0, 1])
        self.assertEqual(cell.open_cell_lst, [0, 1, 1, 0])
        self.assertEqual(cell.cell_val, 9)


class TestCellWallOperationsAndSetters(unittest.TestCase):
    """Tests for wall query/mutation methods, setters, and dunders."""

    def test_has_wall_and_is_open_case_insensitive(self) -> None:
        """Verify has_wall and is_open for upper and lower case directions."""
        cell = Cell([1, 0, 1, 0])
        self.assertTrue(cell.has_wall("N"))
        self.assertTrue(cell.has_wall("n"))
        self.assertFalse(cell.is_open("N"))
        self.assertFalse(cell.is_open("n"))

        self.assertFalse(cell.has_wall("E"))
        self.assertTrue(cell.is_open("e"))

        self.assertTrue(cell.has_wall("s"))
        self.assertFalse(cell.is_open("S"))

        self.assertFalse(cell.has_wall("W"))
        self.assertTrue(cell.is_open("w"))

    def test_open_and_close_wall_with_idempotency(self) -> None:
        """Verify open_wall and close_wall update state and are idempotent."""
        cell = Cell([1, 1, 1, 1])
        self.assertTrue(cell.is_fully_closed())

        cell.close_wall("N")
        self.assertEqual(cell.cell_val, 15)
        self.assertTrue(cell.is_fully_closed())

        cell.open_wall("n")
        self.assertEqual(cell.cell_lst, [0, 1, 1, 1])
        self.assertEqual(cell.cell_val, 14)
        self.assertFalse(cell.is_fully_closed())

        cell.open_wall("N")
        self.assertEqual(cell.cell_val, 14)

        cell.open_wall("e")
        cell.open_wall("S")
        cell.open_wall("w")
        self.assertEqual(cell.cell_val, 0)

        cell.close_wall("W")
        self.assertEqual(cell.cell_val, 8)
        self.assertEqual(cell.cell_lst, [0, 0, 0, 1])

    def test_setters_keep_all_properties_in_sync(self) -> None:
        """Verify cell_val, cell_lst, and open_cell_val setters sync state."""
        cell = Cell()

        cell.cell_val = 10
        self.assertEqual(cell.cell_lst, [0, 1, 0, 1])
        self.assertEqual(cell.open_cell_val, 5)
        self.assertEqual(cell.open_cell_lst, [1, 0, 1, 0])
        self.assertEqual(cell.hex_val, "a")

        cell.cell_val += 1
        self.assertEqual(cell.cell_val, 11)
        self.assertEqual(cell.cell_lst, [1, 1, 0, 1])
        self.assertEqual(cell.hex_val, "b")

        cell.cell_lst = [1, 1, 1, 0]
        self.assertEqual(cell.cell_val, 7)
        self.assertEqual(cell.open_cell_val, 8)
        self.assertEqual(cell.open_cell_lst, [0, 0, 0, 1])
        self.assertEqual(cell.hex_val, "7")

        cell.open_cell_val = 6
        self.assertEqual(cell.cell_val, 9)
        self.assertEqual(cell.cell_lst, [1, 0, 0, 1])
        self.assertEqual(cell.hex_val, "9")

        cell.open_cell_val -= 2
        self.assertEqual(cell.open_cell_val, 4)
        self.assertEqual(cell.cell_val, 11)
        self.assertEqual(cell.cell_lst, [1, 1, 0, 1])
        self.assertEqual(cell.open_cell_lst, [0, 0, 1, 0])

    def test_repr_and_eq(self) -> None:
        """Verify __repr__ and __eq__ behavior."""
        c1 = Cell([1, 0, 0, 1])
        c2 = Cell.from_int(9)
        c3 = Cell.from_hex("a")

        self.assertEqual(repr(c1), "Cell([1, 0, 0, 1])")
        self.assertEqual(c1, c2)
        self.assertNotEqual(c1, c3)
        self.assertFalse(c1 == 9)
        self.assertFalse(c1 == "9")


class TestCellValidation(unittest.TestCase):
    """Tests for strict input validation across constructors and methods."""

    def test_bool_rejected_where_int_expected(self) -> None:
        """Verify bools raise TypeError for int and list-element inputs."""
        cell = Cell()
        for bad_bool in (True, False):
            with self.assertRaises(TypeError):
                Cell([bad_bool, 0, 0, 0])
            with self.assertRaises(TypeError):
                cell.cell_lst = [0, bad_bool, 0, 0]
            with self.assertRaises(TypeError):
                cell.cell_val = bad_bool
            with self.assertRaises(TypeError):
                cell.open_cell_val = bad_bool
            with self.assertRaises(TypeError):
                Cell.from_int(bad_bool)

    def test_wrong_types_raise_type_error(self) -> None:
        """Verify non-list/non-int/non-str inputs raise TypeError."""
        cell = Cell()
        bad_lists: list[Any] = [(1, 0, 0, 0), "1000", 15, 1.5]
        for bad in bad_lists:
            with self.assertRaises(TypeError):
                Cell(bad)
            with self.assertRaises(TypeError):
                cell.cell_lst = bad

        with self.assertRaises(TypeError):
            cell.cell_lst = None  # type: ignore[assignment]

        bad_elements: list[Any] = ["1", 1.0, None, (0,)]
        for elem in bad_elements:
            with self.assertRaises(TypeError):
                Cell([elem, 0, 0, 0])

        bad_ints: list[Any] = ["1", 1.0, None, [1], (1,)]
        for bad_int in bad_ints:
            with self.assertRaises(TypeError):
                cell.cell_val = bad_int
            with self.assertRaises(TypeError):
                cell.open_cell_val = bad_int
            with self.assertRaises(TypeError):
                Cell.from_int(bad_int)

        bad_hex_types: list[Any] = [1, None, ["a"], 1.0, True]
        for bad_hex in bad_hex_types:
            with self.assertRaises(TypeError):
                Cell.from_hex(bad_hex)

    def test_wrong_length_lists_raise_value_error(self) -> None:
        """Verify lists of length != 4 raise ValueError."""
        cell = Cell()
        for bad_len in ([], [1, 0, 1], [1, 0, 1, 0, 1]):
            with self.assertRaises(ValueError):
                Cell(bad_len)
            with self.assertRaises(ValueError):
                cell.cell_lst = bad_len

    def test_invalid_element_values_raise_value_error(self) -> None:
        """Verify list elements outside {0, 1} raise ValueError."""
        cell = Cell()
        for bad_val in (-1, 2, 15):
            with self.assertRaises(ValueError):
                Cell([bad_val, 0, 0, 0])
            with self.assertRaises(ValueError):
                cell.cell_lst = [0, 0, bad_val, 0]

    def test_out_of_range_ints_raise_value_error(self) -> None:
        """Verify integer bitmasks outside 0..15 raise ValueError."""
        cell = Cell()
        for bad_int in (-1, 16, 100):
            with self.assertRaises(ValueError):
                cell.cell_val = bad_int
            with self.assertRaises(ValueError):
                cell.open_cell_val = bad_int
            with self.assertRaises(ValueError):
                Cell.from_int(bad_int)

    def test_invalid_hex_strings_raise_value_error(self) -> None:
        """Verify malformed or multi-char hex strings raise ValueError."""
        for bad_hex in ("", "0x1", "g", "G", "-1", " 1", "10"):
            with self.assertRaises(ValueError):
                Cell.from_hex(bad_hex)

    def test_invalid_directions_raise_type_or_value_error(self) -> None:
        """Verify invalid direction arguments raise TypeError or ValueError."""
        cell = Cell()
        for bad_type in (1, None, True, ["N"]):
            for method in (
                cell.has_wall,
                cell.is_open,
                cell.open_wall,
                cell.close_wall,
            ):
                with self.assertRaises(TypeError):
                    method(bad_type)  # type: ignore[arg-type]

        for bad_dir in ("", "X", "North", "NE", " "):
            for method in (
                cell.has_wall,
                cell.is_open,
                cell.open_wall,
                cell.close_wall,
            ):
                with self.assertRaises(ValueError):
                    method(bad_dir)


class TestMazeIntegration(unittest.TestCase):
    """Integration tests verifying compatibility with maze.py."""

    def test_maze_cells_match_maze_start(self) -> None:
        """Verify all cells in maze.maze are Cell instances matching input."""
        self.assertEqual(len(maze.maze), len(maze.maze_start))
        for r_idx, row in enumerate(maze.maze):
            self.assertEqual(len(row), len(maze.maze_start[r_idx]))
            for c_idx, cell in enumerate(row):
                self.assertIsInstance(cell, Cell)
                self.assertEqual(
                    cell.cell_lst, maze.maze_start[r_idx][c_idx]
                )


if __name__ == "__main__":
    unittest.main()
