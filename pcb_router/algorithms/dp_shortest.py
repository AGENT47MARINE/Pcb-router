import numpy as np
import time
from typing import List, Tuple, Optional, Callable, Set
from models.grid import Grid
from models.node import Node
from utils.path_utils import count_turns

def dp_shortest(grid: Grid, callback: Optional[Callable] = None) -> Tuple[List[Tuple[int, int]], float, int, float]:
    """
    Dynamic Programming: Bottom-up 2D distance table via Iterative Relaxation.
    Solves the shortest path problem by iteratively updating costs.
    """
    start_time = time.time()
    if not grid.start_pos or not grid.end_pos:
        return [], 0, 0, 0

    rows, cols = grid.rows, grid.cols
    # Initialize DP table with infinity
    dp_table = np.full((rows, cols), float('inf'))
    parent_table = np.full((rows, cols), None, dtype=object)
    
    # Base case: start point cost is 0
    dp_table[grid.start_pos] = 0
    
    # Iterative relaxation (like Bellman-Ford on a grid)
    # Max steps needed is rows * cols
    changed = True
    iterations = 0
    max_iters = rows * cols 
    
    while changed and iterations < max_iters:
        changed = False
        iterations += 1
        
        # Optimization: Scan in directions to propagate faster
        for r in range(rows):
            for c in range(cols):
                if grid.data[r, c] == Grid.OBSTACLE:
                    continue
                
                # Check neighbors
                for nr, nc in grid.get_neighbors((r, c)):
                    if dp_table[nr, nc] + 1 < dp_table[r, c]:
                        dp_table[r, c] = dp_table[nr, nc] + 1
                        parent_table[r, c] = (nr, nc)
                        changed = True
                        
                        if callback and iterations % 5 == 0: # Animate sparse updates
                            callback((r, c), "visited")
        
        if iterations % 5 == 0 and callback:
             # Just a heartbeat for the UI
             time.sleep(0.001)

    # Reconstruct path
    path = []
    if dp_table[grid.end_pos] != float('inf'):
        curr = grid.end_pos
        while curr:
            path.append(curr)
            curr = parent_table[curr]
            if curr == grid.start_pos:
                path.append(curr)
                break
        path = path[::-1]

    end_time = time.time()
    cost = dp_table[grid.end_pos] if dp_table[grid.end_pos] != float('inf') else 0
    turns = count_turns(path)

    return path, float(cost), turns, end_time - start_time
