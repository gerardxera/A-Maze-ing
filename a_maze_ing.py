#!/usr/bin/python3
import sys
from pydantic import ValidationError
from mazegen.generator import MazeGenerator, MazeResult
from ui.cli_menu import run_cli_menu
from ui.config_parser import MazeConfig, parse_config_file


class MazeGeneratorAdapter:
    """Adapts MazeGenerator to the interface expected by the CLI menu."""

    def __init__(self, config: MazeConfig) -> None:
        """Initializes the generator with the validated configuration."""
        self._generator = MazeGenerator(
            width=config.width,
            height=config.height,
            entry=config.entry,
            exit_pos=config.exit,
            perfect=config.perfect,
            seed=config.seed,
        )
        self._result: MazeResult | None = None

    def generate(self) -> None:
        """Generates or regenerates the maze using the backend engine."""
        self._result = self._generator.generate()

    def get_grid(self) -> list[list[int]]:
        """Returns the wall matrix (0 to 15) for the renderer."""
        if self._result is None:
            raise RuntimeError("The maze has not been generated yet.")
        return self._result.grid.to_int_matrix()

    def get_shortest_path(self) -> list[tuple[int, int]]:
        """Returns the (x, y) coordinates of the shortest path."""
        if self._result is None:
            raise RuntimeError("The maze has not been generated yet.")
        return list(self._result.path)

    def write_output_file(self, path: str) -> None:
        """Saves the maze to disk using the official output format."""
        if self._result is None:
            raise RuntimeError("The maze has not been generated yet.")
        self._result.save(path)


def main() -> None:
    """Main entry point of the A-Maze-ing application."""
    if len(sys.argv) != 2:
        print(
            "Usage: python3 a_maze_ing.py <config_file>",
            file=sys.stderr,
        )
        sys.exit(1)

    config_path = sys.argv[1]

    try:
        config = parse_config_file(config_path)
        generator = MazeGeneratorAdapter(config)
        generator.generate()
        generator.write_output_file(config.output_file)
        run_cli_menu(generator, config)
    except (
        FileNotFoundError,
        ValueError,
        ValidationError,
        OSError,
        RuntimeError,
    ) as err:
        print(f"Configuration or execution error:\n{err}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
