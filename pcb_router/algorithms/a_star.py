import heapq
import time
import math
from typing import List, Tuple, Optional, Callable
from models.grid import Grid
from models.node import Node
from utils.path_utils import reconstruct_path, count_turns

def heuristic_manhattan(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

def heuristic_euclidean(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)

def a_star(grid: Grid, callback: Optional[Callable] = None) -> Tuple[List[Tuple[int, int]], float, int, float]:
    """
    A* Heuristic Algorithm: Informed Search.
    Uses Manhattan distance with Euclidean tie-breaker.
    """
    start_time = time.time()
    if not grid.start_pos or not grid.end_pos:
        return [], 0, 0, 0

    start_node = Node(grid.start_pos)
    start_node.g = 0
    start_node.h = heuristic_manhattan(grid.start_pos, grid.end_pos)
    start_node.f = start_node.g + start_node.h
    
    open_list = []
    heapq.heappush(open_list, (start_node.f, start_node))
    
    # Store cost-to-reach each node (g-score)
    g_score = {grid.start_pos: 0.0}
    visited_map = {} # pos -> Node

    while open_list:
        _, current_node = heapq.heappop(open_list)
        
        if current_node.pos == grid.end_pos:
            end_time = time.time()
            path = reconstruct_path(current_node)
            return path, current_node.g, count_turns(path), end_time - start_time

        current_node.visited = True
        if callback:
            callback(current_node.pos, "visited")

        for neighbor_pos in grid.get_neighbors(current_node.pos):
            tentative_g = g_score[current_node.pos] + 1
            
            if neighbor_pos not in g_score or tentative_g < g_score[neighbor_pos]:
                g_score[neighbor_pos] = tentative_g
                neighbor_node = Node(neighbor_pos, current_node)
                neighbor_node.g = tentative_g
                # Add tiny tie-breaker to h
                neighbor_node.h = heuristic_manhattan(neighbor_pos, grid.end_pos) + 0.001 * heuristic_euclidean(neighbor_pos, grid.end_pos)
                neighbor_node.f = neighbor_node.g + neighbor_node.h
                
                heapq.heappush(open_list, (neighbor_node.f, neighbor_node))
                if callback:
                    callback(neighbor_pos, "frontier")

    return [], 0, 0, time.time() - start_time

