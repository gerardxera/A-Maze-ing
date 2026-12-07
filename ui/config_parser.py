#!/usr/bin/python3

from pathlib import Path
from typing import Any
from pydantic import (
    BaseModel,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

VALID_KEYS: tuple[str, ...] = (
    "WIDTH",
    "HEIGHT",
    "ENTRY",
    "EXIT",
    "OUTPUT_FILE",
    "PERFECT",
    "SEED",
)

# Límite alto de seguridad defensivo contra ataques DoS o agotamiento de RAM
MAX_MAZE_DIMENSION: int = 300


class MazeConfig(BaseModel):
    width: int = Field(ge=2, description="Maze width (minimum 2)")
    height: int = Field(ge=2, description="Maze height (minimum 2)")
    entry: tuple[int, int]
    exit: tuple[int, int]
    output_file: str = Field(min_length=1)
    perfect: bool
    seed: int | None = None

    @field_validator("entry", "exit", mode="before")
    @classmethod
    def parse_coords(cls, value: Any) -> tuple[int, int]:
        if isinstance(value, tuple) and len(value) == 2:
            return (int(value[0]), int(value[1]))
        if isinstance(value, str):
            parts = [p.strip() for p in value.split(",")]
            if len(parts) != 2:
                raise ValueError(
                    f"Invalid coordinate '{value}'. Expected format: x,y"
                )
            try:
                return (int(parts[0]), int(parts[1]))
            except ValueError as err:
                raise ValueError(
                    f"Coordinates must be integers: '{value}'"
                ) from err
        raise ValueError(f"Invalid type for coordinate: {value}")

    @field_validator("seed", mode="before")
    @classmethod
    def parse_seed(cls, value: Any) -> int | None:
        if value is None:
            return None
        if isinstance(value, str):
            cleaned = value.strip()
            if cleaned == "" or cleaned.lower() == "none":
                return None
            try:
                return int(cleaned)
            except ValueError as err:
                raise ValueError(
                    f"SEED must be an integer or None, got: '{value}'"
                ) from err
        if isinstance(value, int) and not isinstance(value, bool):
            return value
        raise ValueError(f"Invalid SEED: {value}")

    @model_validator(mode="after")
    def check_bounds_and_points(self) -> "MazeConfig":
        if self.width > MAX_MAZE_DIMENSION or self.height > MAX_MAZE_DIMENSION:
            raise ValueError(
                f"Maze size ({self.width}x{self.height}) is too large. "
                "Maximum allowed is "
                f"{MAX_MAZE_DIMENSION}x{MAX_MAZE_DIMENSION}."
            )

        ex, ey = self.entry
        xx, xy = self.exit

        if not (0 <= ex < self.width and 0 <= ey < self.height):
            raise ValueError(
                f"ENTRY {self.entry} out of bounds "
                f"({self.width}x{self.height})"
            )
        if not (0 <= xx < self.width and 0 <= xy < self.height):
            raise ValueError(
                f"EXIT {self.exit} out of bounds "
                f"({self.width}x{self.height})"
            )
        if self.entry == self.exit:
            raise ValueError("ENTRY and EXIT cannot be the same cell")
        return self


def parse_config_file(file_path: str) -> MazeConfig:
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(
            f"Configuration file not found: {file_path}"
        )

    raw_data: dict[str, str] = {}
    content = path.read_text(encoding="utf-8")

    for line_num, raw_line in enumerate(content.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            raise ValueError(
                f"Syntax error on line {line_num}: '{raw_line}'. "
                "Expected KEY=VALUE"
            )
        key, value = line.split("=", maxsplit=1)
        clean_key_upper = key.strip().upper()
        clean_key = key.strip().lower()
        clean_value = value.strip()

        if not clean_key:
            raise ValueError(f"Empty key on line {line_num}")
        if clean_key_upper not in VALID_KEYS:
            allowed = ", ".join(VALID_KEYS)
            raise ValueError(
                f"Error on line {line_num}: "
                f"Unknown config key '{key.strip()}'.\n"
                f"Valid keys are: {allowed}"
            )
        if clean_key in raw_data:
            raise ValueError(
                f"Duplicate key '{key.strip()}' on line {line_num}"
            )
        raw_data[clean_key] = clean_value

    try:
        return MazeConfig.model_validate(raw_data)
    except ValidationError as err:
        details: list[str] = []
        for issue in err.errors():
            loc = ".".join(str(part) for part in issue["loc"]).upper()
            msg = issue["msg"].removeprefix("Value error, ")
            details.append(f"  - {loc}: {msg}" if loc else f"  - {msg}")
        raise ValueError("\n".join(details)) from err
