"""Configuration parsing and validation using Pydantic and python-dotenv."""

from typing import Any, Optional

from dotenv import dotenv_values
from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from mazegen import MazeGenerator

MAX_SIZE = 100


class ConfigError(Exception):
    """Raised when the config file is missing, malformed or invalid."""


class MazeConfig(BaseModel):
    """Validated maze configuration loaded from a config file."""

    model_config = ConfigDict(extra="forbid")

    WIDTH: int = Field(ge=1, le=MAX_SIZE)
    HEIGHT: int = Field(ge=1, le=MAX_SIZE)
    ENTRY: tuple[int, int]
    EXIT: tuple[int, int]
    OUTPUT_FILE: str = Field(min_length=1)
    PERFECT: bool
    SEED: Optional[int] = None

    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def parse_coords(cls, val: Any) -> Any:
        """Convert 'x,y' string to a tuple of two ints."""
        if isinstance(val, str):
            parts = val.strip("() ").split(",")
            if len(parts) != 2:
                raise ValueError("Coordinates must be formatted as 'x,y'")
            return (int(parts[0].strip()), int(parts[1].strip()))
        return val

    @field_validator("PERFECT", mode="before")
    @classmethod
    def parse_bool(cls, val: Any) -> Any:
        """Convert 'True'/'False' string (any case) to a bool."""
        if isinstance(val, bool):
            return val
        if isinstance(val, str):
            lowered = val.strip().lower()
            if lowered == "true":
                return True
            if lowered == "false":
                return False
        raise ValueError("PERFECT must be True or False")

    @field_validator("SEED", mode="before")
    @classmethod
    def parse_none_string(cls, val: Any) -> Any:
        """Treat empty string or 'none' as None (random seed)."""
        if isinstance(val, str) and val.strip().lower() in ("none", ""):
            return None
        return val

    @model_validator(mode="after")
    def validate_maze_constraints(self) -> "MazeConfig":
        """Validate cross-field maze constraints."""
        smallest = 1 if self.PERFECT else 3
        if self.WIDTH < smallest or self.HEIGHT < smallest:
            raise ValueError(
                f"WIDTH and HEIGHT must be at least {smallest}"
                f" when PERFECT={self.PERFECT}"
            )
        if self.WIDTH * self.HEIGHT < 2:
            raise ValueError("the maze needs at least 2 cells")
        for key, (x, y) in (("ENTRY", self.ENTRY), ("EXIT", self.EXIT)):
            if not (0 <= x < self.WIDTH and 0 <= y < self.HEIGHT):
                raise ValueError(
                    f"{key} {x},{y} is outside the "
                    f"{self.WIDTH}x{self.HEIGHT} maze"
                )
        if self.ENTRY == self.EXIT:
            raise ValueError("ENTRY and EXIT must be different cells")
        blocked = MazeGenerator(
            self.WIDTH, self.HEIGHT, self.ENTRY, self.EXIT
        ).pattern_cells()
        for key, cell in (("ENTRY", self.ENTRY), ("EXIT", self.EXIT)):
            if cell in blocked:
                raise ValueError(
                    f"{key} {cell[0]},{cell[1]} is inside the 42 pattern"
                )
        return self


def load_config(filename: str) -> MazeConfig:
    """Load and validate a KEY=VALUE config file into a MazeConfig.

    Args:
        filename: Path of the config file.

    Returns:
        Validated MazeConfig instance.

    Raises:
        ConfigError: If the file cannot be read or fails validation.
    """
    try:
        with open(filename, "r", encoding="utf-8") as file:
            lines = file.readlines()
    except FileNotFoundError:
        raise ConfigError(f"config file '{filename}' not found")
    except (OSError, UnicodeDecodeError) as err:
        raise ConfigError(f"can't read config file '{filename}': {err}")

    seen_keys: set[str] = set()
    for lineno, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in stripped:
            raise ConfigError(
                f"line {lineno}: missing '=' in '{stripped}'"
            )
        key = stripped.split("=", 1)[0].strip().upper()
        if key in seen_keys:
            raise ConfigError(f"line {lineno}: duplicate key '{key}'")
        seen_keys.add(key)

    raw_env = dotenv_values(filename)
    normalized: dict[str, str] = {
        key.strip().upper(): val.strip()
        for key, val in raw_env.items()
        if key is not None and val is not None
    }
    try:
        return MazeConfig.model_validate(normalized)
    except ValidationError as err:
        raise ConfigError(str(err)) from err
