"""Unit tests for path_searcher module."""

import time
import unittest
from typing import Any, cast

from path_searcher import (
    EAST,
    NORTH,
    SOUTH,
    WEST,
    InvalidMazeError,
    PathNotFoundError,
    PathSearcher,
    PathSearcherError,
    find_path_coordinates,
    find_path_directions,
    find_shortest_path,
)


class MockCell:
    """Lightweight mock cell implementing CellProtocol."""

    def __init__(self, cell_val: int) -> None:
        """Initialize MockCell with a 4-bit wall mask."""
        self.cell_val: int = cell_val


def make_cell_from_nesw(nesw: list[int]) -> MockCell:
    """Build a MockCell from a [N, E, S, W] wall list (1=closed, 0=open)."""
    val = 0
    bits = (NORTH, EAST, SOUTH, WEST)
    for flag, bit in zip(nesw, bits):
        if flag:
            val |= bit
    return MockCell(val)


def build_grid_from_nesw(
    raw_grid: list[list[list[int]]],
) -> list[list[MockCell]]:
    """Convert a 2D [N, E, S, W] grid into a 2D MockCell grid."""
    return [
        [make_cell_from_nesw(cell) for cell in row]
        for row in raw_grid
    ]


def build_grid_from_masks(
    masks: list[list[int]],
) -> list[list[MockCell]]:
    """Convert a 2D integer bitmask grid into a 2D MockCell grid."""
    return [[MockCell(val) for val in row] for row in masks]


class TestPathSearcher(unittest.TestCase):
    """Test suite for PathSearcher and convenience functions."""

    def test_sample_5x5_maze(self) -> None:
        """Verify shortest path on the 5x5 sample maze from maze.py."""
        raw_grid = [
            [
                [1, 0, 0, 1],
                [1, 1, 1, 0],
                [1, 0, 0, 1],
                [1, 0, 1, 0],
                [1, 1, 0, 0],
            ],
            [
                [0, 1, 0, 1],
                [1, 0, 0, 1],
                [0, 1, 1, 0],
                [1, 1, 0, 1],
                [0, 1, 0, 1],
            ],
            [
                [0, 0, 1, 1],
                [0, 1, 1, 0],
                [1, 0, 0, 1],
                [0, 1, 1, 0],
                [0, 1, 0, 1],
            ],
            [
                [1, 0, 0, 1],
                [1, 0, 1, 0],
                [0, 1, 1, 0],
                [1, 0, 0, 1],
                [0, 1, 0, 0],
            ],
            [
                [0, 0, 1, 1],
                [1, 0, 1, 0],
                [1, 0, 1, 0],
                [0, 1, 1, 0],
                [0, 1, 1, 1],
            ],
        ]
        grid = build_grid_from_nesw(raw_grid)
        solver = PathSearcher(grid)
        self.assertEqual(solver.width, 5)
        self.assertEqual(solver.height, 5)

        directions, coords = solver.search((0, 0), (4, 4))
        expected_coords = [
            (0, 0),
            (0, 1),
            (0, 2),
            (1, 2),
            (1, 1),
            (2, 1),
            (2, 0),
            (3, 0),
            (4, 0),
            (4, 1),
            (4, 2),
            (4, 3),
            (4, 4),
        ]
        self.assertEqual(directions, "SSENENEESSSS")
        self.assertEqual(len(coords), 13)
        self.assertEqual(coords, expected_coords)

    def test_shortest_path_with_cycles_imperfect_maze(self) -> None:
        """Select shortest path when multiple routes and cycles exist."""
        # 3x3 open grid with outer border closed (PERFECT=False)
        # Top-left (0,0) to bottom-right (2,2) has length 4, no infinite loop.
        masks = [
            [NORTH | WEST, NORTH, NORTH | EAST],
            [WEST, 0, EAST],
            [SOUTH | WEST, SOUTH, SOUTH | EAST],
        ]
        grid = build_grid_from_masks(masks)
        directions, coords = find_shortest_path(grid, (0, 0), (2, 2))
        self.assertEqual(len(directions), 4)
        self.assertEqual(len(coords), 5)
        self.assertEqual(coords[0], (0, 0))
        self.assertEqual(coords[-1], (2, 2))

        # Asymmetric loop: direct east path (2 steps) vs detour south (6 steps)
        masks_asym = [
            [NORTH | WEST, NORTH | SOUTH, NORTH | EAST],
            [WEST | EAST, 0xF, WEST | EAST],
            [SOUTH | WEST, NORTH | SOUTH, SOUTH | EAST],
        ]
        grid_asym = build_grid_from_masks(masks_asym)
        dirs_asym, coords_asym = find_shortest_path(grid_asym, (0, 0), (2, 0))
        self.assertEqual(dirs_asym, "EE")
        self.assertEqual(coords_asym, [(0, 0), (1, 0), (2, 0)])

    def test_wall_coherence_blocks_inconsistent_wall(self) -> None:
        """Block movement when outgoing wall is open but neighbor is closed."""
        # (0, 0) has EAST open (mask 0), (1, 0) has WEST closed (mask WEST)
        grid = build_grid_from_masks([[0, WEST]])
        with self.assertRaises(PathNotFoundError):
            find_shortest_path(grid, (0, 0), (1, 0))

        # (0, 0) has SOUTH open, (0, 1) has NORTH closed
        grid_vert = build_grid_from_masks([[0], [NORTH]])
        with self.assertRaises(PathNotFoundError):
            find_shortest_path(grid_vert, (0, 0), (0, 1))

    def test_42_closed_cells_obstacles_and_blocked_endpoints(self) -> None:
        """Handle 0xF closed cells as obstacles and unreachable endpoints."""
        # 3x3 grid where center (1, 1) is 0xF ('42' pattern cell)
        masks = [
            [NORTH | WEST, NORTH, NORTH | EAST],
            [WEST | EAST, 0xF, WEST | EAST],
            [SOUTH | WEST, SOUTH, SOUTH | EAST],
        ]
        grid = build_grid_from_masks(masks)

        # Path from (0, 0) to (2, 2) must go around center
        directions, coords = find_shortest_path(grid, (0, 0), (2, 2))
        self.assertNotIn((1, 1), coords)
        self.assertEqual(len(directions), 4)

        # Closed cell as entry or exit raises PathNotFoundError
        with self.assertRaises(PathNotFoundError):
            find_shortest_path(grid, (1, 1), (2, 2))
        with self.assertRaises(PathNotFoundError):
            find_shortest_path(grid, (0, 0), (1, 1))

    def test_entry_equals_exit(self) -> None:
        """Return empty directions and single-element path when entry==exit."""
        grid_1x1 = build_grid_from_masks([[0xF]])
        self.assertEqual(
            find_shortest_path(grid_1x1, (0, 0), (0, 0)),
            ("", [(0, 0)]),
        )

        grid_2x2 = build_grid_from_masks([[0, 0], [0, 0]])
        self.assertEqual(
            find_shortest_path(grid_2x2, (1, 1), (1, 1)),
            ("", [(1, 1)]),
        )

    def test_large_maze_performance_and_correctness(self) -> None:
        """Solve a 100x100 open maze quickly and accurately."""
        size = 100
        masks = [[0 for _ in range(size)] for _ in range(size)]
        grid = build_grid_from_masks(masks)

        start_time = time.perf_counter()
        directions, coords = find_shortest_path(
            grid, (0, 0), (size - 1, size - 1)
        )
        elapsed = time.perf_counter() - start_time

        expected_steps = 2 * (size - 1)
        self.assertEqual(len(directions), expected_steps)
        self.assertEqual(len(coords), expected_steps + 1)
        self.assertEqual(coords[0], (0, 0))
        self.assertEqual(coords[-1], (size - 1, size - 1))
        self.assertLess(elapsed, 1.0)

    def test_invalid_grids_raise_invalid_maze_error(self) -> None:
        """Reject None, empty, ragged, str/bytes, and invalid cell grids."""
        invalid_grids: list[Any] = [
            None,
            [],
            [[]],
            "not a grid",
            b"bytes",
            [[MockCell(0)], [MockCell(0), MockCell(0)]],
            ["ab", "cd"],
            [b"ab", b"cd"],
            [[None]],
            [[object()]],
            [[MockCell(cast(Any, True))]],
            [[MockCell(cast(Any, False))]],
            [[MockCell(cast(Any, "1"))]],
            [[MockCell(-1)]],
            [[MockCell(16)]],
            123,
        ]
        for bad_grid in invalid_grids:
            with self.subTest(bad_grid=bad_grid):
                with self.assertRaises(InvalidMazeError):
                    PathSearcher(bad_grid)

    def test_invalid_coordinates_raise_invalid_maze_error(self) -> None:
        """Reject malformed, boolean, or out-of-bounds entry/exit coords."""
        solver = PathSearcher(build_grid_from_masks([[0, 0], [0, 0]]))
        bad_points: list[Any] = [
            None,
            "00",
            b"00",
            (0,),
            (0, 0, 0),
            (True, 0),
            (0, False),
            (0.5, 0),
            ("0", 0),
            (-1, 0),
            (0, -1),
            (2, 0),
            (0, 2),
            123,
        ]
        for bad_pt in bad_points:
            with self.subTest(bad_pt=bad_pt):
                with self.assertRaises(InvalidMazeError):
                    solver.search(bad_pt, (0, 0))
                with self.assertRaises(InvalidMazeError):
                    solver.search((0, 0), bad_pt)

    def test_disconnected_components(self) -> None:
        """Raise PathNotFoundError when entry and exit are disconnected."""
        grid = build_grid_from_masks([
            [EAST, WEST],
            [EAST, WEST],
        ])
        with self.assertRaises(PathNotFoundError):
            find_shortest_path(grid, (0, 0), (1, 1))

    def test_convenience_wrappers_and_exception_hierarchy(self) -> None:
        """Verify convenience wrappers and exception inheritance."""
        self.assertTrue(issubclass(InvalidMazeError, PathSearcherError))
        self.assertTrue(issubclass(InvalidMazeError, ValueError))
        self.assertTrue(issubclass(PathNotFoundError, PathSearcherError))

        grid = build_grid_from_masks([[0, 0], [0, 0]])
        dirs = find_path_directions(grid, (0, 0), (1, 1))
        coords = find_path_coordinates(grid, (0, 0), (1, 1))
        self.assertEqual(len(dirs), 2)
        self.assertEqual(len(coords), 3)
        self.assertEqual(coords[0], (0, 0))
        self.assertEqual(coords[-1], (1, 1))


if __name__ == "__main__":
    unittest.main()
