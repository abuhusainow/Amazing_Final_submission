"""Configuration parser and validator for the A-Maze-ing project."""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path

MANDATORY_KEYS: frozenset[str] = frozenset(
    {"WIDTH", "HEIGHT", "ENTRY", "EXIT", "OUTPUT_FILE", "PERFECT"}
)
OPTIONAL_KEYS: frozenset[str] = frozenset(
    {"SEED", "ALGORITHM", "DISPLAY_MODE"}
)
ALLOWED_KEYS: frozenset[str] = MANDATORY_KEYS | OPTIONAL_KEYS

_STRICT_INT_PATTERN = re.compile(r"-?[0-9]+")


class ConfigError(Exception):
    """Raised when the maze configuration file is invalid or unreadable."""


@dataclass(frozen=True)
class MazeConfig:
    """Validated configuration parameters for maze generation and display."""

    width: int
    height: int
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str
    perfect: bool
    seed: int | None = None
    algorithm: str = "SIMPLE"
    display_mode: str = "GRAPHICAL"


def _read_config_text(path: Path) -> str:
    """Read and validate raw UTF-8 text from a configuration file."""
    try:
        if not path.exists():
            raise ConfigError(f"Configuration file not found: {path}")
        if path.is_dir():
            raise ConfigError(
                f"Configuration path is a directory, not a file: {path}"
            )
        content = path.read_text(encoding="utf-8")
    except ConfigError:
        raise
    except PermissionError as exc:
        raise ConfigError(
            f"Permission denied reading configuration file: {path}"
        ) from exc
    except UnicodeDecodeError as exc:
        raise ConfigError(
            f"Configuration file is not valid UTF-8: {path}"
        ) from exc
    except OSError as exc:
        raise ConfigError(
            f"Failed to read configuration file '{path}': {exc}"
        ) from exc

    if "\x00" in content:
        raise ConfigError(
            f"Configuration file contains null bytes: {path}"
        )
    return content


def _parse_key_value_lines(content: str) -> dict[str, str]:
    """Parse non-empty, non-comment lines into normalized key-value pairs."""
    raw_values: dict[str, str] = {}
    for line_num, line in enumerate(content.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" not in line:
            raise ConfigError(
                f"Line {line_num}: missing '=' separator in '{stripped}'"
            )
        raw_key, raw_val = line.split("=", maxsplit=1)
        key = raw_key.strip().upper()
        value = raw_val.strip()

        if not key:
            raise ConfigError(f"Line {line_num}: empty configuration key")
        if not value:
            raise ConfigError(
                f"Line {line_num}: empty value for key '{key}'"
            )
        if key not in ALLOWED_KEYS:
            raise ConfigError(
                f"Line {line_num}: unknown configuration key '{key}'"
            )
        if key in raw_values:
            raise ConfigError(
                f"Line {line_num}: duplicate configuration key '{key}'"
            )
        raw_values[key] = value

    if not raw_values:
        raise ConfigError(
            "Configuration file is empty or contains only comments"
        )
    return raw_values


def _parse_strict_int(value: str, field_name: str) -> int:
    """Parse a strict base-10 integer string without underscores or floats."""
    if not _STRICT_INT_PATTERN.fullmatch(value):
        raise ConfigError(
            f"Invalid integer for {field_name}: '{value}'"
        )
    return int(value)


def _parse_positive_int(value: str, field_name: str) -> int:
    """Parse a strict integer and ensure it is strictly greater than zero."""
    parsed = _parse_strict_int(value, field_name)
    if parsed <= 0:
        raise ConfigError(
            f"{field_name} must be greater than 0, got {parsed}"
        )
    return parsed


def _parse_coordinates(
    value: str,
    field_name: str,
    width: int,
    height: int,
) -> tuple[int, int]:
    """Parse 'x,y' coordinates and validate they lie within maze bounds."""
    parts = value.split(",")
    if len(parts) != 2:
        raise ConfigError(
            f"{field_name} must be in 'x,y' format, got '{value}'"
        )
    x_str, y_str = (part.strip() for part in parts)
    x = _parse_strict_int(x_str, f"{field_name}.x")
    y = _parse_strict_int(y_str, f"{field_name}.y")

    if not (0 <= x < width) or not (0 <= y < height):
        raise ConfigError(
            f"{field_name} ({x},{y}) is out of bounds for "
            f"maze size {width}x{height}"
        )
    return (x, y)


def _parse_bool(value: str, field_name: str) -> bool:
    """Parse a strict case-insensitive 'True' or 'False' boolean string."""
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise ConfigError(
        f"{field_name} must be 'True' or 'False', got '{value}'"
    )


def _parse_seed(value: str | None) -> int | None:
    """Parse optional SEED as None or a strict integer."""
    if value is None or value.lower() == "none":
        return None
    return _parse_strict_int(value, "SEED")


def _validate_output_file(value: str) -> str:
    """Validate OUTPUT_FILE is non-empty, null-free, and not a directory."""
    if not value:
        raise ConfigError("OUTPUT_FILE must not be empty")
    if "\x00" in value:
        raise ConfigError("OUTPUT_FILE must not contain null bytes")
    try:
        if Path(value).is_dir():
            raise ConfigError(
                f"OUTPUT_FILE points to an existing directory: '{value}'"
            )
    except ConfigError:
        raise
    except OSError as exc:
        raise ConfigError(
            f"Invalid OUTPUT_FILE path '{value}': {exc}"
        ) from exc
    return value


def _validate_non_empty_str(value: str, field_name: str) -> str:
    """Validate an optional string field is non-empty."""
    if not value:
        raise ConfigError(f"{field_name} must not be empty")
    return value


def parse_config(file_path: str | Path) -> MazeConfig:
    """Load, parse, and validate a maze configuration file."""
    path = Path(file_path)
    content = _read_config_text(path)
    raw = _parse_key_value_lines(content)

    missing = sorted(MANDATORY_KEYS - raw.keys())
    if missing:
        raise ConfigError(
            f"Missing mandatory configuration keys: {', '.join(missing)}"
        )

    width = _parse_positive_int(raw["WIDTH"], "WIDTH")
    height = _parse_positive_int(raw["HEIGHT"], "HEIGHT")
    entry = _parse_coordinates(raw["ENTRY"], "ENTRY", width, height)
    exit_pt = _parse_coordinates(raw["EXIT"], "EXIT", width, height)

    if entry == exit_pt:
        raise ConfigError(
            f"ENTRY and EXIT must be different coordinates, both are {entry}"
        )

    output_file = _validate_output_file(raw["OUTPUT_FILE"])
    perfect = _parse_bool(raw["PERFECT"], "PERFECT")
    seed = _parse_seed(raw.get("SEED"))
    algorithm = _validate_non_empty_str(
        raw.get("ALGORITHM", "SIMPLE"), "ALGORITHM"
    )
    display_mode = _validate_non_empty_str(
        raw.get("DISPLAY_MODE", "GRAPHICAL"), "DISPLAY_MODE"
    )

    return MazeConfig(
        width=width,
        height=height,
        entry=entry,
        exit=exit_pt,
        output_file=output_file,
        perfect=perfect,
        seed=seed,
        algorithm=algorithm,
        display_mode=display_mode,
    )


def load_config_safe(file_path: str | Path) -> MazeConfig | None:
    """Parse configuration safely, printing ConfigError to stderr."""
    try:
        return parse_config(file_path)
    except ConfigError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return None


def main(argv: list[str] | None = None) -> int:
    """CLI entry point to validate a maze configuration file."""
    args = sys.argv[1:] if argv is None else argv
    if len(args) > 1:
        print(
            "Error: Expected at most one configuration file argument",
            file=sys.stderr,
        )
        return 1

    target = args[0] if args else "config.txt"
    config = load_config_safe(target)
    return 0 if config is not None else 1


if __name__ == "__main__":
    sys.exit(main())
