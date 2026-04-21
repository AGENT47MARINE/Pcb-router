from typing import List, Tuple
from utils.path_utils import count_turns

def calculate_path_length(path: List[Tuple[int, int]]) -> float:
    """Manhattan distance length of the path."""
    if not path: return 0.0
    return float(len(path) - 1)

def calculate_turns(path: List[Tuple[int, int]]) -> int:
    """Count number of 90-degree turns."""
    return count_turns(path)

def calculate_optimality(path_cost: float, optimal_cost: float) -> float:
    """Ratio of path cost to optimal cost (Lower is better, 1.0 is perfect)."""
    if optimal_cost == 0: return 0.0
    return path_cost / optimal_cost
