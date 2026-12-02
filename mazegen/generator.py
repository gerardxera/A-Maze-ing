#!/usr/bin/python3
"""Main module providing the public MazeGenerator interface."""

import random
from dataclasses import dataclass

from mazegen.encoder import (
    encode_grid_to_hex,
    save_maze_to_file,
    serialize_maze,
)
from mazegen.grid import Grid
from mazegen.pattern42 import apply_pattern_42
from mazegen.solver import find_shortest_path, path_to_directions
from mazegen.strategies.backtracker import RecursiveBacktracker
from mazegen.strategies.base import GenerationStrategy
from mazegen.strategies.pacman_board import PacmanBoard


@dataclass
class MazeResult:
    """Container for generated maze results."""

    grid: Grid
    entry: tuple[int, int]
    exit_pos: tuple[int, int]
    path: list[tuple[int, int]]
    solution: str
    seed: int

    def to_string(self) -> str:
        """Return the maze serialized in the official format."""
        return serialize_maze(self.grid, self.entry, self.exit_pos)

    def save(self, filepath: str) -> None:
        """Save the maze to a text file."""
        save_maze_to_file(filepath, self.grid, self.entry, self.exit_pos)


class MazeGenerator:
    """Main facade for maze generation and solving."""

    def __init__(
        self,
        width: int = 20,
        height: int = 15,
        entry: tuple[int, int] = (0, 0),
        exit_pos: tuple[int, int] | None = None,
        perfect: bool = False,
        seed: int | None = None,
        strategy: GenerationStrategy | None = None,
    ) -> None:
        """Initialize default parameters for the generator.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            entry: Entry (x, y) coordinates.
            exit_pos: Exit (x, y) coordinates.
            perfect: True for a perfect maze; False for Pac-Man mode.
            seed: Optional seed for reproducibility.
            strategy: Optional custom generation strategy.
        """
        self.width: int = width
        self.height: int = height
        self.entry: tuple[int, int] = entry
        self.exit_pos: tuple[int, int] | None = exit_pos
        self.perfect: bool = perfect
        self.seed: int | None = seed
        self.strategy: GenerationStrategy | None = strategy
        self._result: MazeResult | None = None

    def generate(
        self,
        width: int | None = None,
        height: int | None = None,
        entry: tuple[int, int] | None = None,
        exit_pos: tuple[int, int] | None = None,
        perfect: bool | None = None,
        seed: int | None = None,
        random_seed: bool = False,
    ) -> MazeResult:
        """Generate and solve a complete maze.

        Args:
            width: Grid width (overrides __init__ value).
            height: Grid height (overrides __init__ value).
            entry: Start (x, y) coordinates.
            exit_pos: End (x, y) coordinates.
            perfect: True for perfect maze, False for imperfect.
            seed: Optional seed for strict reproducibility.
            random_seed: If True, ignore fixed seed and pick a new one.

        Returns:
            MazeResult containing grid, coordinates, path, and solution.

        Raises:
            ValueError: If dimensions or coordinates are invalid.
        """
        w = width if width is not None else self.width
        h = height if height is not None else self.height
        ent = entry if entry is not None else self.entry
        ext_cfg = exit_pos if exit_pos is not None else self.exit_pos
        is_perf = perfect if perfect is not None else self.perfect

        if random_seed:
            active_seed = random.SystemRandom().randint(0, 2**32 - 1)
        elif seed is not None:
            active_seed = seed
        elif self.seed is not None:
            active_seed = self.seed
        else:
            active_seed = random.SystemRandom().randint(0, 2**32 - 1)

        if w <= 0 or h <= 0:
            raise ValueError("Maze dimensions must be positive.")

        actual_exit = ext_cfg if ext_cfg is not None else (w - 1, h - 1)

        if not (0 <= ent[0] < w and 0 <= ent[1] < h):
            raise ValueError(f"Entry {ent} is out of bounds.")
        if not (0 <= actual_exit[0] < w and 0 <= actual_exit[1] < h):
            raise ValueError(f"Exit {actual_exit} is out of bounds.")
        if ent == actual_exit:
            raise ValueError(
                "Entry and exit must have distinct coordinates."
            )

        random.seed(active_seed)

        grid = Grid(w, h)
        apply_pattern_42(grid)

        ent_cell = grid.get_cell(ent[0], ent[1])
        ext_cell = grid.get_cell(actual_exit[0], actual_exit[1])
        if (ent_cell is not None and ent_cell.is_42_cell) or (
            ext_cell is not None and ext_cell.is_42_cell
        ):
            raise ValueError(
                "Entry or exit collides with a '42' pattern cell."
            )

        selected = self.strategy
        if selected is None:
            selected = RecursiveBacktracker() if is_perf else PacmanBoard()

        selected.generate(grid, ent, actual_exit)

        path = find_shortest_path(grid, ent, actual_exit)
        solution = path_to_directions(path)

        self._result = MazeResult(
            grid=grid,
            entry=ent,
            exit_pos=actual_exit,
            path=path,
            solution=solution,
            seed=active_seed,
        )
        return self._result

    def _require_result(self) -> MazeResult:
        """Ensure generate() has been called before accessing results."""
        if self._result is None:
            raise RuntimeError(
                "Must call generate() before accessing the result."
            )
        return self._result

    def get_grid(self) -> list[list[int]]:
        """Return the integer matrix with cell wall states."""
        return self._require_result().grid.to_int_matrix()

    def get_shortest_path(self) -> list[tuple[int, int]]:
        """Return the sequence of coordinates for the shortest path."""
        return self._require_result().path

    def get_seed(self) -> int:
        """Return the active seed used for the latest maze."""
        return self._require_result().seed

    def get_path_directions(self) -> str:
        """Return the shortest path serialized as text ('NESW')."""
        return self._require_result().solution

    def to_hex_output(self) -> str:
        """Serialize the complete grid into hexadecimal format."""
        res = self._require_result()
        return "\n".join(encode_grid_to_hex(res.grid))

    def write_output_file(self, path: str) -> None:
        """Write the output file in the required format."""
        self._require_result().save(path)
