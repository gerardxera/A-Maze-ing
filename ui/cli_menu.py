#!/usr/bin/python3

import shutil
import time
from typing import Protocol
from ui.config_parser import MazeConfig
from ui.renderer.ascii_renderer import AsciiRenderer, WALL_ALL


class MazeGeneratorProtocol(Protocol):
    """Contract of methods required from the maze generator."""

    def generate(self, random_seed: bool = False) -> None:
        """Generates or regenerates the maze."""
        ...

    def get_grid(self) -> list[list[int]]:
        """Returns the integer matrix (0 to 15) representing walls."""
        ...

    def get_shortest_path(self) -> list[tuple[int, int]]:
        """Returns the (x, y) coordinates of the shortest path."""
        ...

    def write_output_file(self, path: str) -> None:
        """Saves the hex-encoded maze to an output file."""
        ...

    def get_seed(self) -> int:
        """Returns the active seed of the current maze."""
        ...


def _clear_screen() -> None:
    print("\033[H\033[2J\033[3J", end="", flush=True)


def _has_42_pattern(grid: list[list[int]]) -> bool:
    """Return True if the grid contains closed cells for the '42' pattern."""
    return any(cell == WALL_ALL for row in grid for cell in row)


def _get_screen_warning(width: int, height: int) -> str:
    """Return a warning if the maze exceeds the current terminal size."""
    term_size = shutil.get_terminal_size(fallback=(120, 40))
    needed_cols = width * 4 + 1
    needed_rows = height * 2 + 14
    if needed_cols > term_size.columns or needed_rows > term_size.lines:
        return (
            f"Warning: Maze ({needed_cols}x{needed_rows} chars) exceeds "
            f"terminal ({term_size.columns}x{term_size.lines}). "
            "Maximize window or zoom out."
        )
    return ""


def _print_menu_options(
    renderer: AsciiRenderer,
    config: MazeConfig,
    current_seed: int,
    status_msg: str,
    warnings: list[str],
) -> None:
    path_state = "VISIBLE" if renderer.show_path else "HIDDEN"
    mode_state = "Perfect (1 path)" if config.perfect else "Pac-Man"

    print("-" * 58)
    print(
        f"Size: {config.width}x{config.height} | "
        f"Mode: {mode_state} | Seed: {current_seed}"
    )
    print(
        f"Walls: {renderer.wall_color_name} | "
        f"'42' Color: {renderer.pattern42_color_name} | "
        f"Path: {path_state}"
    )
    print("-" * 58)
    print("  [1] Generate new maze")
    print("  [2] Show / Hide shortest path")
    print("  [3] Change wall color")
    print("  [4] Change '42' pattern color")
    print("  [5] Exit")
    print("-" * 58)
    for warning in warnings:
        print(f"!! {warning}")
    if status_msg:
        print(f">> {status_msg}")


def _animate_path(
    renderer: AsciiRenderer,
    grid: list[list[int]],
    config: MazeConfig,
    path: list[tuple[int, int]],
) -> None:
    """Animate the path step-by-step from entry to exit."""
    for step in range(1, len(path) + 1):
        _clear_screen()
        renderer.render(grid, config.entry, config.exit, path[:step])
        time.sleep(0.035)


def run_cli_menu(
    generator: MazeGeneratorProtocol,
    config: MazeConfig,
) -> None:
    renderer = AsciiRenderer()
    status_msg: str = f"Maze saved to '{config.output_file}'."

    while True:
        _clear_screen()
        grid = generator.get_grid()
        path = generator.get_shortest_path()
        current_seed = generator.get_seed()

        warnings: list[str] = []
        if not _has_42_pattern(grid):
            warnings.append(
                "Warning: Maze is too small to display the '42' pattern."
            )
        screen_warn = _get_screen_warning(config.width, config.height)
        if screen_warn:
            warnings.append(screen_warn)

        renderer.render(grid, config.entry, config.exit, path)
        _print_menu_options(
            renderer, config, current_seed, status_msg, warnings
        )
        status_msg = ""

        try:
            choice = input("Choose an option (1-5): ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting A-Maze-ing. Goodbye!")
            break

        if choice == "1":
            generator.generate(random_seed=True)
            generator.write_output_file(config.output_file)
            status_msg = (
                f"New maze (Seed: {generator.get_seed()}) "
                f"saved to '{config.output_file}'."
            )
        elif choice == "2":
            renderer.toggle_path()
            if renderer.show_path:
                _animate_path(renderer, grid, config, path)
                status_msg = "Path display enabled."
            else:
                status_msg = "Path display hidden."
        elif choice == "3":
            renderer.next_wall_color()
            status_msg = f"Wall color: {renderer.wall_color_name}."
        elif choice == "4":
            renderer.next_42_color()
            status_msg = (
                f"'42' pattern color: {renderer.pattern42_color_name}."
            )
        elif choice == "5" or choice.lower() in {"q", "exit", "quit"}:
            print("Closing visualizer. Goodbye!")
            break
        else:
            status_msg = "Invalid option. Enter a number from 1 to 5."
