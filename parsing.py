import os
import sys
from typing import Any
from pydantic import BaseModel, Field, ValidationError, field_validator

if len(sys.argv) < 2:
    print("ERROR: Missing config file path.", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
except ImportError:
    print(
        "ERROR: python-dotenv is not installed. Run:\n"
        "\tpip install python-dotenv")
    sys.exit(1)

load_dotenv(sys.argv[1])


class MazeConfig(BaseModel):
    WIDTH: int = Field(gt=0, lt=100)
    HEIGHT: int = Field(gt=0, lt=100)
    ENTRY: tuple[int, int] = (HEIGHT, WIDTH)  # (Y, X)
    EXIT: tuple[int, int] = (0, 0)
    OUTPUT_FILE: str = Field(min_length=1)
    PERFECT: bool = False
    SEED: int = 0

    # Convert the Entry And Exit into a Tuple
    # the before mode takes Any-Type that is why we use ANY type hin for val.
    @field_validator("ENTRY", "EXIT", mode="before")
    @classmethod
    def parse_coords(cls, val: Any) -> Any:
        if isinstance(val, str):
            parts = val.strip("() ").split(",")
            if len(parts) != 2:
                raise ValueError("Coordinates must be formatted as 'x,y'")
            return (int(parts[0]), int(parts[1]))
        return val

    # In Case User enter None or leaves empty. We make sure that the proper
    # value is set for SEED. Min is 0 representing "no seed set".
    # if seed is a string "42" it will be passed on to Pydantic which will
    # turn it into a int. If its a string other than "None" Pydantic will
    # raise an error.
    @field_validator("SEED", mode="before")
    @classmethod
    def parse_none_string(cls, val: Any) -> Any:
        if isinstance(val, str) and val.strip().lower() in ("none", ""):
            return 0
        return val


try:
    env_vars = {key: val for key, val in os.environ.items() if val is not None}
    config = MazeConfig.model_validate(env_vars)
except ValidationError as e:
    print(f"Configuration Error:\n{e}", file=sys.stderr)
    sys.exit(1)


print(
    config.WIDTH, type(config.WIDTH), "\n",
    config.HEIGHT, type(config.HEIGHT), "\n",
    config.ENTRY, type(config.ENTRY), "\n",
    config.EXIT, type(config.EXIT), "\n",
    config.OUTPUT_FILE, type(config.OUTPUT_FILE), "\n",
    config.PERFECT, type(config.PERFECT), "\n",
    config.SEED, type(config.SEED), "\n",
)