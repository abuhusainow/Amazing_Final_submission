"""Cell representation and wall bitmask utilities for the A-Maze-ing maze."""

from __future__ import annotations

_DIRECTION_BITS: dict[str, int] = {
    "N": 1,
    "E": 2,
    "S": 4,
    "W": 8,
}
_BITS: tuple[int, ...] = (1, 2, 4, 8)
_VALID_HEX_CHARS: str = "0123456789abcdefABCDEF"


class Cell:
    """Represent a single maze cell with four directional walls.

    Walls are encoded as a 4-bit integer bitmask following the 42 A-Maze-ing
    convention:
        - bit 0 (1): North ('N'), index 0 in ``cell_lst``
        - bit 1 (2): East ('E'), index 1 in ``cell_lst``
        - bit 2 (4): South ('S'), index 2 in ``cell_lst``
        - bit 3 (8): West ('W'), index 3 in ``cell_lst``

    A bit value of ``1`` indicates a closed wall; ``0`` indicates an open
    passage.
    """

    def __init__(self, cell_lst: list[int] | None = None) -> None:
        """Initialize a Cell from an optional ``[N, E, S, W]`` wall list.

        Args:
            cell_lst: Optional list of four integers (``0`` or ``1``)
                representing ``[N, E, S, W]`` walls. Defaults to ``None``,
                which initializes an open cell ``[0, 0, 0, 0]``.
        """
        self._cell_val: int = 0
        if cell_lst is not None:
            self.cell_lst = cell_lst

    @staticmethod
    def _validate_bitmask(val: int) -> int:
        """Validate that ``val`` is an int (not bool) in range ``0..15``.

        Args:
            val: Integer bitmask value to validate.

        Returns:
            The validated integer bitmask.

        Raises:
            TypeError: If ``val`` is a ``bool`` or not an ``int``.
            ValueError: If ``val`` is outside ``0..15``.
        """
        if isinstance(val, bool) or not isinstance(val, int):
            raise TypeError(
                f"Expected int (not bool), got {type(val).__name__}."
            )
        if not 0 <= val <= 15:
            raise ValueError(f"Bitmask value must be in 0..15, got {val}.")
        return val

    @staticmethod
    def _validate_direction(direction: str) -> int:
        """Validate a cardinal direction string and return its bitmask.

        Args:
            direction: Cardinal direction (``'N'``, ``'E'``, ``'S'``, ``'W'``,
                case-insensitive).

        Returns:
            Bitmask integer (``1``, ``2``, ``4``, or ``8``) for the direction.

        Raises:
            TypeError: If ``direction`` is not a ``str``.
            ValueError: If ``direction`` is not one of ``'N'``, ``'E'``,
                ``'S'``, ``'W'``.
        """
        if not isinstance(direction, str):
            raise TypeError(
                f"Direction must be str, got {type(direction).__name__}."
            )
        bit = _DIRECTION_BITS.get(direction.upper())
        if bit is None:
            raise ValueError(
                f"Invalid direction {direction!r}; expected N, E, S, or W."
            )
        return bit

    @staticmethod
    def _bits_to_list(val: int) -> list[int]:
        """Convert a 4-bit integer bitmask into a fresh ``[N, E, S, W]`` list.

        Args:
            val: Integer bitmask in ``0..15``.

        Returns:
            Fresh list of four integers (``0`` or ``1``).
        """
        return [1 if (val & bit) else 0 for bit in _BITS]

    @property
    def cell_val(self) -> int:
        """Return the closed-wall bitmask integer in ``0..15``."""
        return self._cell_val

    @cell_val.setter
    def cell_val(self, val: int) -> None:
        """Set the closed-wall bitmask integer in ``0..15``."""
        self._cell_val = self._validate_bitmask(val)

    @property
    def cell_lst(self) -> list[int]:
        """Return a fresh ``[N, E, S, W]`` list of closed-wall flags."""
        return self._bits_to_list(self._cell_val)

    @cell_lst.setter
    def cell_lst(self, lst: list[int]) -> None:
        """Validate and set walls from a ``[N, E, S, W]`` list of ``0``/``1``.

        Args:
            lst: List of four integers in ``{0, 1}``.

        Raises:
            TypeError: If ``lst`` is not a ``list`` or contains non-``int`` or
                ``bool`` elements.
            ValueError: If ``lst`` does not have length 4 or contains integers
                other than ``0`` or ``1``.
        """
        if not isinstance(lst, list):
            raise TypeError(
                f"cell_lst must be a list, got {type(lst).__name__}."
            )
        if len(lst) != 4:
            raise ValueError(
                f"cell_lst must have length 4, got {len(lst)}."
            )
        val = 0
        for bit, item in zip(_BITS, lst):
            if isinstance(item, bool) or not isinstance(item, int):
                raise TypeError(
                    "cell_lst elements must be int (not bool), "
                    f"got {type(item).__name__}."
                )
            if item not in (0, 1):
                raise ValueError(
                    f"cell_lst elements must be 0 or 1, got {item}."
                )
            if item == 1:
                val |= bit
        self._cell_val = val

    @property
    def open_cell_val(self) -> int:
        """Return the open-passage bitmask integer in ``0..15``."""
        return self._cell_val ^ 15

    @open_cell_val.setter
    def open_cell_val(self, val: int) -> None:
        """Set walls from an open-passage bitmask integer in ``0..15``."""
        self._cell_val = self._validate_bitmask(val) ^ 15

    @property
    def open_cell_lst(self) -> list[int]:
        """Return a fresh ``[N, E, S, W]`` list of open-passage flags."""
        return self._bits_to_list(self.open_cell_val)

    @property
    def hex_val(self) -> str:
        """Return the lowercase single-character hex representation."""
        return format(self._cell_val, "x")

    def has_wall(self, direction: str) -> bool:
        """Return ``True`` if the wall in ``direction`` is closed."""
        bit = self._validate_direction(direction)
        return bool(self._cell_val & bit)

    def is_open(self, direction: str) -> bool:
        """Return ``True`` if the passage in ``direction`` is open."""
        return not self.has_wall(direction)

    def open_wall(self, direction: str) -> None:
        """Open the wall in ``direction`` (idempotent if already open)."""
        bit = self._validate_direction(direction)
        self._cell_val &= ~bit

    def close_wall(self, direction: str) -> None:
        """Close the wall in ``direction`` (idempotent if already closed)."""
        bit = self._validate_direction(direction)
        self._cell_val |= bit

    def is_fully_closed(self) -> bool:
        """Return ``True`` when all four walls are closed."""
        return self._cell_val == 15

    def to_hex(self) -> str:
        """Return the lowercase single-character hex representation."""
        return self.hex_val

    @classmethod
    def from_int(cls, val: int) -> Cell:
        """Construct a ``Cell`` from a closed-wall bitmask in ``0..15``.

        Args:
            val: Closed-wall bitmask integer (``0..15``).

        Returns:
            A new ``Cell`` instance with the specified bitmask.
        """
        cell = cls()
        cell.cell_val = val
        return cell

    @classmethod
    def from_hex(cls, hex_str: str) -> Cell:
        """Construct a ``Cell`` from a single hexadecimal character.

        Args:
            hex_str: Single character in ``'0123456789abcdefABCDEF'``.

        Returns:
            A new ``Cell`` instance corresponding to ``hex_str``.

        Raises:
            TypeError: If ``hex_str`` is not a ``str``.
            ValueError: If ``hex_str`` is not a single hex character.
        """
        if not isinstance(hex_str, str):
            raise TypeError(
                f"hex_str must be str, got {type(hex_str).__name__}."
            )
        if len(hex_str) != 1 or hex_str not in _VALID_HEX_CHARS:
            raise ValueError(
                f"hex_str must be a single hex char, got {hex_str!r}."
            )
        return cls.from_int(int(hex_str, 16))

    def __repr__(self) -> str:
        """Return an unambiguous string representation of the ``Cell``."""
        return f"Cell({self.cell_lst!r})"

    def __eq__(self, other: object) -> bool:
        """Return ``True`` if ``other`` is a ``Cell`` with equal walls."""
        if not isinstance(other, Cell):
            return NotImplemented
        return self._cell_val == other._cell_val


if __name__ == "__main__":
    test = Cell([1, 0, 0, 1])
    print("Cell_list:", test.cell_lst)
    print("Cell_wall_val:", test.cell_val)
    print("Cell_hex_val:", test.hex_val)
    print("Cell_open_walls:", test.open_cell_val)
    print("Cell_open_list:", test.open_cell_lst)

    test.open_cell_val -= 2
    print("After open_cell_val -= 2:")
    print("Cell_wall_val:", test.cell_val)
    print("Cell_open_walls:", test.open_cell_val)
    print("Cell_open_list:", test.open_cell_lst)
