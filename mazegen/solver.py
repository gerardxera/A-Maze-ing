#!/usr/bin/python3
"""Maze solving utilities using Dijkstra's algorithm."""

from collections.abc import Callable
import heapq

from mazegen.grid import Grid

CostFn = Callable[[tuple[int, int], tuple[int, int]], float]


def _reconstruct_path(
    parent: dict[tuple[int, int], tuple[int, int]],
    exit_pos: tuple[int, int],
) -> list[tuple[int, int]]:
    """Rebuild the path from entry to exit_pos in O(k) time."""
    path: list[tuple[int, int]] = []
    curr: tuple[int, int] | None = exit_pos
    while curr is not None:
        path.append(curr)
        curr = parent.get(curr)
    path.reverse()
    return path


def find_shortest_path(
    grid: Grid,
    entry: tuple[int, int],
    exit_pos: tuple[int, int],
    cost_fn: CostFn | None = None,
) -> list[tuple[int, int]]:
    """Find the shortest path between entry and exit_pos using Dijkstra.

    Defaults to uniform cost (1.0), matching BFS optimality while
    supporting custom non-negative edge weights.
    """
    start_cell = grid.get_cell(entry[0], entry[1])
    target_cell = grid.get_cell(exit_pos[0], exit_pos[1])

    if start_cell is None or target_cell is None:
        return []
    if start_cell.is_42_cell or target_cell.is_42_cell:
        return []
    if entry == exit_pos:
        return [entry]

    distances: dict[tuple[int, int], float] = {entry: 0.0}
    parent: dict[tuple[int, int], tuple[int, int]] = {}
    # Flat tuple (dist, x, y) avoids comparing Cell instances on ties.
    heap: list[tuple[float, int, int]] = [(0.0, entry[0], entry[1])]

    while heap:
        curr_dist, x, y = heapq.heappop(heap)
        curr = (x, y)

        # Skip stale heap entries (lazy deletion).
        if curr_dist > distances.get(curr, float("inf")):
            continue

        if curr == exit_pos:
            return _reconstruct_path(parent, exit_pos)

        current_cell = grid.get_cell(x, y)
        if current_cell is None:
            continue

        for neighbor, wall in grid.get_neighbors(current_cell):
            if neighbor.is_42_cell or current_cell.has_wall(wall):
                continue

            neigh = (neighbor.x, neighbor.y)
            if cost_fn is not None:
                step = cost_fn(curr, neigh)
                if step < 0:
                    raise ValueError("Dijkstra does not allow negative costs.")
            else:
                step = 1.0

            new_dist = curr_dist + step
            if new_dist < distances.get(neigh, float("inf")):
                distances[neigh] = new_dist
                parent[neigh] = curr
                heapq.heappush(heap, (new_dist, neigh[0], neigh[1]))

    return []


def path_to_directions(path: list[tuple[int, int]]) -> str:
    """Convert an ordered coordinate path into a continuous NESW string.

    Args:
        path: List of sequential (x, y) coordinates from start to end.

    Returns:
        Continuous cardinal direction string (e.g. 'EESWNN').
    """
    if len(path) < 2:
        return ""

    directions: list[str] = []
    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]
        dx = x2 - x1
        dy = y2 - y1

        if dx == 1 and dy == 0:
            directions.append("E")
        elif dx == -1 and dy == 0:
            directions.append("W")
        elif dx == 0 and dy == 1:
            directions.append("S")
        elif dx == 0 and dy == -1:
            directions.append("N")

    return "".join(directions)
