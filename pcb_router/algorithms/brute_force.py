import time
from typing import List, Tuple, Optional, Callable, Set
from models.grid import Grid
from models.node import Node
from utils.path_utils import count_turns

def brute_force(grid: Grid, callback: Optional[Callable] = None) -> Tuple[List[Tuple[int, int]], float, int, float]:
    """
    Brute Force: Recursive Backtracking with Pruning & 5s Timeout.
    Complexity: O(4^n)
    """
    start_time = time.time()
    if not grid.start_pos or not grid.end_pos:
        return [], 0, 0, 0

    best_path = []
    min_cost = float('inf')
    timeout = 5.0 # Seconds

    def backtrack(current_pos: Tuple[int, int], current_path: List[Tuple[int, int]], current_cost: float, visited: Set[Tuple[int, int]]):
        nonlocal best_path, min_cost
        
        # Check timeout
        if time.time() - start_time > timeout:
            return

        # Pruning
        if current_cost >= min_cost:
            return

        # Base case
        if current_pos == grid.end_pos:
            min_cost = current_cost
            best_path = list(current_path)
            return

        # Animation callback
        if callback:
            callback(current_pos, "visited")

        # Exploration: Sort neighbors by distance to goal to find path faster (Heuristic-guided DFS)
        neighbors = grid.get_neighbors(current_pos)
        neighbors.sort(key=lambda p: abs(p[0] - grid.end_pos[0]) + abs(p[1] - grid.end_pos[1]))

        for nr, nc in neighbors:
            if (nr, nc) not in visited:
                visited.add((nr, nc))
                current_path.append((nr, nc))
                backtrack((nr, nc), current_path, current_cost + 1, visited)
                current_path.pop()
                visited.remove((nr, nc))

    backtrack(grid.start_pos, [grid.start_pos], 0, {grid.start_pos})
    
    end_time = time.time()
    turns = count_turns(best_path)
    return best_path, float(min_cost) if min_cost != float('inf') else 0, turns, end_time - start_time
