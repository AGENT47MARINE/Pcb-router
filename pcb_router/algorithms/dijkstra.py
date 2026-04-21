import heapq
import time
from typing import List, Tuple, Optional, Callable
from models.grid import Grid
from models.node import Node
from utils.path_utils import reconstruct_path, count_turns

def dijkstra(grid: Grid, callback: Optional[Callable] = None) -> Tuple[List[Tuple[int, int]], float, int, float]:
    """
    Dijkstra's Algorithm: Greedy Uniform Cost Search.
    Returns: (path, cost, turns, execution_time)
    """
    start_time = time.time()
    if not grid.start_pos or not grid.end_pos:
        return [], 0, 0, 0

    rows, cols = grid.rows, grid.cols
    start_node = Node(grid.start_pos)
    
    open_list = []
    heapq.heappush(open_list, (0, start_node))
    closed_set = {}  # pos -> cost
    
    nodes_map = {grid.start_pos: start_node}

    while open_list:
        current_cost, current_node = heapq.heappop(open_list)
        
        if current_node.pos in closed_set and closed_set[current_node.pos] <= current_cost:
            continue
        
        closed_set[current_node.pos] = current_cost
        current_node.visited = True
        
        # Visualization callback
        if callback:
            callback(current_node.pos, "visited")

        if current_node.pos == grid.end_pos:
            end_time = time.time()
            path = reconstruct_path(current_node)
            return path, current_cost, count_turns(path), end_time - start_time

        for neighbor_pos in grid.get_neighbors(current_node.pos):
            new_cost = current_cost + 1 # Uniform cost
            
            if neighbor_pos not in closed_set or new_cost < closed_set.get(neighbor_pos, float('inf')):
                neighbor_node = Node(neighbor_pos, current_node)
                neighbor_node.g = new_cost
                neighbor_node.f = new_cost
                nodes_map[neighbor_pos] = neighbor_node
                heapq.heappush(open_list, (new_cost, neighbor_node))
                
                if callback:
                    callback(neighbor_pos, "frontier")

    return [], 0, 0, time.time() - start_time
