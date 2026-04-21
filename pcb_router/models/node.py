from typing import Optional, Tuple

class Node:
    """
    Represents a single cell (node) in the PCB grid.
    Used for pathfinding state tracking.
    """
    def __init__(self, pos: Tuple[int, int], parent: Optional['Node'] = None):
        self.pos = pos  # (row, col)
        self.parent = parent
        
        # Costs for A* and Dijkstra
        self.g = 0.0  # Cost from start to this node
        self.h = 0.0  # Heuristic cost to end
        self.f = 0.0  # Total cost (g + h)
        
        # For visualization
        self.visited = False
        self.is_frontier = False

    def __lt__(self, other: 'Node'):
        """Priority queue comparison (based on f-cost)."""
        return self.f < other.f

    @property
    def x(self) -> int:
        return self.pos[1]

    @property
    def y(self) -> int:
        return self.pos[0]
