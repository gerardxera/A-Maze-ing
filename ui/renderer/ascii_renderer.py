#!/usr/bin/python3
"""ASCII maze renderer with configurable colors and wall styles."""

from typing import NamedTuple

RESET: str = "\033[0m"
BOLD: str = "\033[1m"

WALL_COLORS: dict[str, str] = {
    "White": "\033[97m",
    "Cyan": "\033[96m",
    "Green": "\033[92m",
    "Yellow": "\033[93m",
    "Magenta": "\033[95m",
    "Blue": "\033[94m",
    "Orange": "\033[38;5;208m",
    "Violet": "\033[38;5;141m",
    "Pink": "\033[38;5;213m",
    "Turquoise": "\033[38;5;45m",
    "Lime": "\033[38;5;118m",
    "Gray": "\033[90m",
}

PATTERN_42_COLORS: dict[str, str] = {
    "Magenta": "\033[95m",
    "Cyan": "\033[96m",
    "Yellow": "\033[93m",
    "Blue": "\033[94m",
    "White": "\033[97m",
    "Orange": "\033[38;5;208m",
    "Violet": "\033[38;5;141m",
    "Pink": "\033[38;5;213m",
    "Gold": "\033[38;5;220m",
    "Emerald": "\033[38;5;48m",
}

ENTRY_COLOR: str = "\033[1;92m"
EXIT_COLOR: str = "\033[1;91m"
PATH_COLOR: str = "\033[1;93m"

WALL_NORTH: int = 1
WALL_EAST: int = 2
WALL_SOUTH: int = 4
WALL_WEST: int = 8
WALL_ALL: int = 15

MAX_RENDER_WIDTH: int = 50
MAX_RENDER_HEIGHT: int = 24


class WallStyle(NamedTuple):
    """Wall rendering style (horizontal segment must be 3 chars)."""

    name: str
    h_wall: str
    v_wall: str
    corner: str


WALL_STYLES: tuple[WallStyle, ...] = (
    WallStyle("Classic", "---", "|", "+"),
    WallStyle("Arcade", "═══", "║", "╬"),
    WallStyle("Neon", "───", "│", "┼"),
    WallStyle("Cyberpunk", "───", "│", "·"),
    WallStyle("Heavy", "━━━", "┃", "╋"),
    WallStyle("Dashed", "┄┄┄", "┆", "┼"),
)


class AsciiRenderer:
    """Renders the maze grid in the terminal using ANSI styles."""

    def __init__(self) -> None:
        self._wall_names: list[str] = list(WALL_COLORS.keys())
        self._p42_names: list[str] = list(PATTERN_42_COLORS.keys())
        self._wall_idx: int = 0
        self._p42_idx: int = 0
        self._style_idx: int = 0
        self.show_path: bool = False

    @property
    def wall_color_name(self) -> str:
        return self._wall_names[self._wall_idx]

    @property
    def pattern42_color_name(self) -> str:
        return self._p42_names[self._p42_idx]

    @property
    def current_style(self) -> WallStyle:
        return WALL_STYLES[self._style_idx]

    @property
    def wall_style_name(self) -> str:
        return self.current_style.name

    def toggle_path(self) -> None:
        self.show_path = not self.show_path

    def next_wall_color(self) -> None:
        self._wall_idx = (self._wall_idx + 1) % len(self._wall_names)

    def next_42_color(self) -> None:
        self._p42_idx = (self._p42_idx + 1) % len(self._p42_names)

    def next_wall_style(self) -> None:
        self._style_idx = (self._style_idx + 1) % len(WALL_STYLES)

    def _format_cell_interior(
        self,
        coord: tuple[int, int],
        cell_val: int,
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        path_set: set[tuple[int, int]],
    ) -> str:
        if coord == entry:
            return f"{ENTRY_COLOR} E {RESET}"
        if coord == exit_pos:
            return f"{EXIT_COLOR} X {RESET}"
        if cell_val == WALL_ALL:
            p42_ansi = PATTERN_42_COLORS[self.pattern42_color_name]
            return f"{p42_ansi}███{RESET}"
        if self.show_path and coord in path_set:
            return f"{PATH_COLOR} ● {RESET}"
        return "   "

    def render(
        self,
        grid: list[list[int]],
        entry: tuple[int, int],
        exit_pos: tuple[int, int],
        path: list[tuple[int, int]],
    ) -> None:
        if not grid or not grid[0]:
            print("Error: Maze matrix is empty.")
            return

        height = len(grid)
        width = len(grid[0])

        if width > MAX_RENDER_WIDTH or height > MAX_RENDER_HEIGHT:
            print("\033[1;33m" + "=" * 58)
            print(
                f"WARNING: Maze size ({width}x{height}) "
                "exceeds screen limit "
                f"({MAX_RENDER_WIDTH}x{MAX_RENDER_HEIGHT})."
            )
            print(
                "Console rendering is omitted to prevent "
                "terminal line wrapping."
            )
            print(
                "The maze has been successfully generated "
                "and saved to the output file."
            )
            print("=" * 58 + "\033[0m")
            return

        w_ansi = WALL_COLORS[self.wall_color_name]
        style = self.current_style
        h_wall = f"{style.h_wall}{style.corner}"
        h_empty = f"{' ' * len(style.h_wall)}{style.corner}"
        v_wall = f"{w_ansi}{style.v_wall}{RESET}"
        path_set = set(path)

        top_parts: list[str] = [f"{w_ansi}{style.corner}"]
        for x in range(width):
            has_north = bool(grid[0][x] & WALL_NORTH)
            top_parts.append(h_wall if has_north else h_empty)
        top_parts.append(RESET)
        print("".join(top_parts))

        for y in range(height):
            body_parts: list[str] = []
            bottom_parts: list[str] = [f"{w_ansi}{style.corner}"]

            for x in range(width):
                val = grid[y][x]
                if x == 0:
                    has_west = bool(val & WALL_WEST)
                    body_parts.append(v_wall if has_west else " ")

                interior = self._format_cell_interior(
                    (x, y), val, entry, exit_pos, path_set
                )
                body_parts.append(interior)

                has_east = bool(val & WALL_EAST)
                body_parts.append(v_wall if has_east else " ")

                has_south = bool(val & WALL_SOUTH)
                bottom_parts.append(h_wall if has_south else h_empty)

            bottom_parts.append(RESET)
            print("".join(body_parts))
            print("".join(bottom_parts))
