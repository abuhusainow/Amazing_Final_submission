"""Shortest-path solver for 2D grid mazes using Breadth-First Search."""

from collections import deque
from collections.abc import Sequence
from typing import Protocol

NORTH: int = 1
EAST: int = 2
SOUTH: int = 4
WEST: int = 8

_DIRECTIONS: tuple[tuple[int, int, int, str, int], ...] = (
    (NORTH, 0, -1, "N", SOUTH),
    (EAST, 1, 0, "E", WEST),
    (SOUTH, 0, 1, "S", NORTH),
    (WEST, -1, 0, "W", EAST),
)

__all__ = [
    "NORTH",
    "EAST",
    "SOUTH",
    "WEST",
    "PathSearcherError",
    "InvalidMazeError",
    "PathNotFoundError",
    "CellProtocol",
    "PathSearcher",
    "find_shortest_path",
    "find_path_directions",
    "find_path_coordinates",
]


class PathSearcherError(Exception):
    """Base exception for all path searcher errors."""


class InvalidMazeError(PathSearcherError, ValueError):
    """Raised when the maze grid or coordinates are invalid."""


class PathNotFoundError(PathSearcherError):
    """Raised when no valid path exists between entry and exit."""


class CellProtocol(Protocol):
    """Structural protocol for maze cells exposing a 4-bit wall mask."""

    cell_val: int


class PathSearcher:
    """BFS shortest-path solver for a validated 2D maze grid."""

    def __init__(self, maze_grid: Sequence[Sequence[CellProtocol]]) -> None:
        """Validate the maze grid and initialize solver dimensions.

        Args:
            maze_grid: 2D sequence of cells indexed as maze_grid[y][x].

        Raises:
            InvalidMazeError: If the grid is empty, non-rectangular, or
                contains invalid cells.
        """
        self._width, self._height = self._validate_grid(maze_grid)
        self._grid: Sequence[Sequence[CellProtocol]] = maze_grid

    @property
    def width(self) -> int:
        """Return the number of columns in the maze."""
        return self._width

    @property
    def height(self) -> int:
        """Return the number of rows in the maze."""
        return self._height

    @staticmethod
    def _validate_grid(
        maze_grid: Sequence[Sequence[CellProtocol]],
    ) -> tuple[int, int]:
        """Validate that maze_grid is a non-empty rectangular cell grid."""
        if (
            not isinstance(maze_grid, Sequence)
            or isinstance(maze_grid, (str, bytes, bytearray))
            or len(maze_grid) == 0
        ):
            raise InvalidMazeError(
                "maze_grid must be a non-empty 2D sequence."
            )

        first_row = maze_grid[0]
        if (
            not isinstance(first_row, Sequence)
            or isinstance(first_row, (str, bytes, bytearray))
            or len(first_row) == 0
        ):
            raise InvalidMazeError(
                "maze_grid rows must be non-empty sequences."
            )

        height = len(maze_grid)
        width = len(first_row)

        for y, row in enumerate(maze_grid):
            if (
                not isinstance(row, Sequence)
                or isinstance(row, (str, bytes, bytearray))
            ):
                raise InvalidMazeError(
                    f"Row {y} must be a sequence."
                )
            if len(row) != width:
                raise InvalidMazeError(
                    f"Row {y} has length {len(row)}, expected {width}."
                )
            for x, cell in enumerate(row):
                if cell is None:
                    raise InvalidMazeError(
                        f"Cell at ({x}, {y}) must not be None."
                    )
                cell_val = getattr(cell, "cell_val", None)
                if (
                    isinstance(cell_val, bool)
                    or not isinstance(cell_val, int)
                    or not (0 <= cell_val <= 15)
                ):
                    raise InvalidMazeError(
                        f"Cell at ({x}, {y}) has invalid cell_val: "
                        f"{cell_val!r}."
                    )

        return (width, height)

    def _validate_point(
        self,
        point: object,
        name: str,
    ) -> tuple[int, int]:
        """Validate a 2D coordinate (x, y) against maze bounds."""
        if (
            not isinstance(point, Sequence)
            or isinstance(point, (str, bytes, bytearray))
            or len(point) != 2
        ):
            raise InvalidMazeError(
                f"{name} must be a 2-element coordinate sequence."
            )

        x, y = point[0], point[1]
        if (
            isinstance(x, bool)
            or not isinstance(x, int)
            or isinstance(y, bool)
            or not isinstance(y, int)
        ):
            raise InvalidMazeError(
                f"{name} coordinates must be integers."
            )

        if not (0 <= x < self._width and 0 <= y < self._height):
            raise InvalidMazeError(
                f"{name} {(x, y)} is out of bounds for "
                f"{self._width}x{self._height} maze."
            )

        return (x, y)

    @staticmethod
    def _reconstruct_path(
        goal: tuple[int, int],
        parents: dict[tuple[int, int], tuple[tuple[int, int], str] | None],
    ) -> tuple[str, list[tuple[int, int]]]:
        """Reconstruct direction string and coordinate list from parents."""
        directions: list[str] = []
        coords: list[tuple[int, int]] = []
        curr: tuple[int, int] | None = goal

        while curr is not None:
            coords.append(curr)
            parent_info = parents[curr]
            if parent_info is None:
                curr = None
            else:
                parent_coord, direction = parent_info
                directions.append(direction)
                curr = parent_coord

        directions.reverse()
        coords.reverse()
        return ("".join(directions), coords)

    def search(
        self,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
    ) -> tuple[str, list[tuple[int, int]]]:
        """Find the shortest path from entry to exit_pos using BFS.

        Args:
            entry: Starting coordinate (x, y).
            exit_pos: Target coordinate (x, y).

        Returns:
            A tuple of (directions_string, coordinate_list) where
            coordinate_list includes both entry and exit_pos.

        Raises:
            InvalidMazeError: If entry or exit_pos is invalid or out of bounds.
            PathNotFoundError: If no valid path connects entry to exit_pos.
        """
        start = self._validate_point(entry, "entry")
        goal = self._validate_point(exit_pos, "exit_pos")

        if start == goal:
            return ("", [start])

        queue: deque[tuple[int, int]] = deque([start])
        visited: set[tuple[int, int]] = {start}
        parents: dict[
            tuple[int, int], tuple[tuple[int, int], str] | None
        ] = {start: None}

        while queue:
            cx, cy = queue.popleft()
            if (cx, cy) == goal:
                return self._reconstruct_path(goal, parents)

            current_val = self._grid[cy][cx].cell_val
            for bit, dx, dy, direction, opposite in _DIRECTIONS:
                if current_val & bit:
                    continue
                nx, ny = cx + dx, cy + dy
                if not (0 <= nx < self._width and 0 <= ny < self._height):
                    continue
                if (nx, ny) in visited:
                    continue
                neighbor_val = self._grid[ny][nx].cell_val
                if neighbor_val & opposite:
                    continue
                visited.add((nx, ny))
                parents[(nx, ny)] = ((cx, cy), direction)
                queue.append((nx, ny))

        raise PathNotFoundError(
            f"No path found from {start} to {goal}."
        )


def find_shortest_path(
    maze_grid: Sequence[Sequence[CellProtocol]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
) -> tuple[str, list[tuple[int, int]]]:
    """Find the shortest path in maze_grid from entry to exit_pos.

    Args:
        maze_grid: 2D sequence of cells indexed as maze_grid[y][x].
        entry: Starting coordinate (x, y).
        exit_pos: Target coordinate (x, y).

    Returns:
        A tuple of (directions_string, coordinate_list).
    """
    return PathSearcher(maze_grid).search(entry, exit_pos)


def find_path_directions(
    maze_grid: Sequence[Sequence[CellProtocol]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
) -> str:
    """Return only the shortest-path direction string from entry to exit."""
    directions, _ = find_shortest_path(maze_grid, entry, exit_pos)
    return directions


def find_path_coordinates(
    maze_grid: Sequence[Sequence[CellProtocol]],
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
) -> list[tuple[int, int]]:
    """Return only the shortest-path coordinate list from entry to exit."""
    _, coords = find_shortest_path(maze_grid, entry, exit_pos)
    return coords
