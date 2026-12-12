"""Comprehensive unit tests for the A-Maze-ing configuration parser."""

from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr
from dataclasses import FrozenInstanceError
from pathlib import Path
from unittest.mock import patch

from parser import (
    ConfigError,
    MazeConfig,
    load_config_safe,
    main,
    parse_config,
)

BASE_CONFIG: dict[str, str] = {
    "WIDTH": "20",
    "HEIGHT": "15",
    "ENTRY": "0,0",
    "EXIT": "19,14",
    "OUTPUT_FILE": "maze.txt",
    "PERFECT": "True",
}


class TestParser(unittest.TestCase):
    """Unit test suite for parser.py."""

    def setUp(self) -> None:
        """Create a temporary directory for test configuration files."""
        self._tmp_dir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp_dir.name)

    def tearDown(self) -> None:
        """Clean up the temporary directory."""
        self._tmp_dir.cleanup()

    def _write_cfg(self, content: str, name: str = "cfg.txt") -> Path:
        """Write text content to a temporary config file."""
        path = self.tmp_path / name
        path.write_text(content, encoding="utf-8")
        return path

    def _format_cfg(self, overrides: dict[str, str] | None = None) -> str:
        """Build a valid config string with optional key overrides."""
        data = dict(BASE_CONFIG)
        if overrides:
            data.update(overrides)
        return "\n".join(f"{k}={v}" for k, v in data.items()) + "\n"

    def test_workspace_config_txt(self) -> None:
        """Verify the workspace config.txt parses cleanly."""
        workspace_cfg = Path(__file__).resolve().parent / "config.txt"
        cfg = parse_config(workspace_cfg)
        self.assertEqual(
            cfg,
            MazeConfig(
                width=20,
                height=15,
                entry=(0, 0),
                exit=(19, 14),
                output_file="maze.txt",
                perfect=True,
                seed=None,
                algorithm="SIMPLE",
                display_mode="GRAPHICAL",
            ),
        )

    def test_valid_custom_configs_and_formatting(self) -> None:
        """Test case-insensitive keys, whitespace, comments, and optionals."""
        content = (
            "# Header comment\n"
            "\n"
            "  width  =  10 \n"
            "HeIgHt = 8\n"
            "entry = 1 , 2 \n"
            "EXIT = 9,7\n"
            "output_file = out/maze.txt\n"
            "perfect = false\n"
            "seed = -42\n"
            "algorithm = PRIM\n"
            "display_mode = ASCII\n"
            "   # Trailing comment\n"
        )
        cfg = parse_config(self._write_cfg(content))
        self.assertEqual(cfg.width, 10)
        self.assertEqual(cfg.height, 8)
        self.assertEqual(cfg.entry, (1, 2))
        self.assertEqual(cfg.exit, (9, 7))
        self.assertEqual(cfg.output_file, "out/maze.txt")
        self.assertFalse(cfg.perfect)
        self.assertEqual(cfg.seed, -42)
        self.assertEqual(cfg.algorithm, "PRIM")
        self.assertEqual(cfg.display_mode, "ASCII")

    def test_valid_seed_variants(self) -> None:
        """Test SEED as positive int, zero, and case-insensitive None."""
        for raw_seed, expected in [
            ("0", 0),
            ("12345", 12345),
            ("none", None),
            ("NONE", None),
        ]:
            with self.subTest(raw_seed=raw_seed):
                path = self._write_cfg(self._format_cfg({"SEED": raw_seed}))
                cfg = parse_config(path)
                self.assertEqual(cfg.seed, expected)

    def test_maze_config_is_frozen(self) -> None:
        """Verify MazeConfig is immutable."""
        cfg = parse_config(self._write_cfg(self._format_cfg()))
        with self.assertRaises(FrozenInstanceError):
            setattr(cfg, "width", 99)

    def test_file_errors(self) -> None:
        """Test missing, directory, permission, empty, binary, and null."""
        with self.assertRaises(ConfigError):
            parse_config(self.tmp_path / "does_not_exist.txt")

        with self.assertRaises(ConfigError):
            parse_config(self.tmp_path)

        empty_path = self._write_cfg("", "empty.txt")
        with self.assertRaises(ConfigError):
            parse_config(empty_path)

        comments_only = self._write_cfg("# only comments\n\n  # more\n")
        with self.assertRaises(ConfigError):
            parse_config(comments_only)

        binary_path = self.tmp_path / "binary.txt"
        binary_path.write_bytes(b"\xff\xfe\x00\x01")
        with self.assertRaises(ConfigError):
            parse_config(binary_path)

        null_path = self._write_cfg("WIDTH=10\x00\nHEIGHT=10\n")
        with self.assertRaises(ConfigError):
            parse_config(null_path)

        valid_path = self._write_cfg(self._format_cfg())
        with patch.object(
            Path, "read_text", side_effect=PermissionError("denied")
        ):
            with self.assertRaises(ConfigError):
                parse_config(valid_path)

        with patch.object(Path, "read_text", side_effect=OSError("io err")):
            with self.assertRaises(ConfigError):
                parse_config(valid_path)

    def test_syntax_and_key_errors(self) -> None:
        """Test missing '=', empty key/value, duplicates, and unknown keys."""
        bad_lines = [
            "WIDTH 10\n",
            "=10\n",
            "WIDTH=\n",
            self._format_cfg() + "WIDTH=25\n",
            self._format_cfg() + "width=25\n",
            self._format_cfg() + "UNKNOWN_KEY=foo\n",
        ]
        for content in bad_lines:
            with self.subTest(content=content):
                with self.assertRaises(ConfigError):
                    parse_config(self._write_cfg(content))

    def test_missing_mandatory_keys(self) -> None:
        """Test that omitting any mandatory key raises ConfigError."""
        for missing_key in BASE_CONFIG:
            with self.subTest(missing_key=missing_key):
                subset = {
                    k: v for k, v in BASE_CONFIG.items() if k != missing_key
                }
                content = "\n".join(f"{k}={v}" for k, v in subset.items())
                with self.assertRaises(ConfigError) as ctx:
                    parse_config(self._write_cfg(content))
                self.assertIn(missing_key, str(ctx.exception))

    def test_invalid_width_and_height(self) -> None:
        """Test invalid values for WIDTH and HEIGHT."""
        bad_dims = ["0", "-5", "10.5", "10.0", "abc", "True", "1_0"]
        for key in ("WIDTH", "HEIGHT"):
            for val in bad_dims:
                with self.subTest(key=key, val=val):
                    path = self._write_cfg(self._format_cfg({key: val}))
                    with self.assertRaises(ConfigError):
                        parse_config(path)

    def test_invalid_entry_and_exit(self) -> None:
        """Test malformed, negative, out-of-bounds, and equal coords."""
        bad_coords = [
            "0",
            "0,0,0",
            "(0,0)",
            "a,b",
            "1.5,2",
            ",0",
            "0,",
            "-1,0",
            "0,-1",
            "20,0",
            "0,15",
        ]
        for key in ("ENTRY", "EXIT"):
            for val in bad_coords:
                with self.subTest(key=key, val=val):
                    path = self._write_cfg(self._format_cfg({key: val}))
                    with self.assertRaises(ConfigError):
                        parse_config(path)

        same_path = self._write_cfg(
            self._format_cfg({"ENTRY": "5,5", "EXIT": "5,5"})
        )
        with self.assertRaises(ConfigError):
            parse_config(same_path)

    def test_invalid_perfect(self) -> None:
        """Test invalid boolean strings for PERFECT."""
        for val in ("yes", "no", "1", "0", "maybe", "t"):
            with self.subTest(val=val):
                path = self._write_cfg(self._format_cfg({"PERFECT": val}))
                with self.assertRaises(ConfigError):
                    parse_config(path)

    def test_invalid_output_file(self) -> None:
        """Test OUTPUT_FILE pointing to an existing directory."""
        out_dir = self.tmp_path / "existing_dir"
        out_dir.mkdir()
        path = self._write_cfg(
            self._format_cfg({"OUTPUT_FILE": str(out_dir)})
        )
        with self.assertRaises(ConfigError):
            parse_config(path)

    def test_invalid_seed(self) -> None:
        """Test invalid SEED values."""
        for val in ("1.5", "abc", "True", "1_0"):
            with self.subTest(val=val):
                path = self._write_cfg(self._format_cfg({"SEED": val}))
                with self.assertRaises(ConfigError):
                    parse_config(path)

    def test_load_config_safe_and_main(self) -> None:
        """Test safe wrapper and CLI helper return codes and stderr."""
        valid_path = self._write_cfg(self._format_cfg(), "valid.txt")
        invalid_path = self._write_cfg("WIDTH=bad\n", "invalid.txt")

        self.assertIsNotNone(load_config_safe(valid_path))

        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            result = load_config_safe(invalid_path)
        self.assertIsNone(result)
        self.assertTrue(err_buf.getvalue().startswith("Error: "))

        self.assertEqual(main([str(valid_path)]), 0)

        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            code = main([str(invalid_path)])
        self.assertEqual(code, 1)
        self.assertTrue(err_buf.getvalue().startswith("Error: "))

        err_buf = io.StringIO()
        with redirect_stderr(err_buf):
            code = main(["a.txt", "b.txt"])
        self.assertEqual(code, 1)
        self.assertIn("Error:", err_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
