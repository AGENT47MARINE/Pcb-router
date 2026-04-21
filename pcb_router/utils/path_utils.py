from typing import List, Tuple, Optional
from models.node import Node

def reconstruct_path(end_node: Node) -> List[Tuple[int, int]]:
    """Generic path reconstruction from leaf node to root."""
    path = []
    curr = end_node
    while curr:
        path.append(curr.pos)
        curr = curr.parent
    return path[::-1]

def count_turns(path: List[Tuple[int, int]]) -> int:
    """Calculates the number of 90-degree turns in a sequence of coordinates."""
    if len(path) < 3:
        return 0
    
    turns = 0
    for i in range(1, len(path) - 1):
        p1 = path[i-1]
        p2 = path[i]
        p3 = path[i+1]
        
        # Direction vectors
        dir1 = (p2[0]-p1[0], p2[1]-p1[1])
        dir2 = (p3[0]-p2[0], p3[1]-p2[1])
        
        if dir1 != dir2:
            turns += 1
    return turns

def validate_path_no_intersection(path: List[Tuple[int, int]], blocked: set) -> bool:
    """Verifies that no cell in the path intersects with the blocked set."""
    for cell in path:
        if cell in blocked:
            return False
    return True
