import numpy as np
from typing import Tuple, List, Optional
import random

class Grid:
    """
    The PCB Board representation using a NumPy matrix.
    0: Empty, 1: Obstacle, 2: Start, 3: End
    """
    EMPTY = 0
    OBSTACLE = 1
    START = 2
    END = 3

    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.data = np.zeros((rows, cols), dtype=int)
        self.start_pos: Optional[Tuple[int, int]] = None
        self.end_pos: Optional[Tuple[int, int]] = None

    def set_cell(self, row: int, col: int, value: int):
        if not (0 <= row < self.rows and 0 <= col < self.cols):
            return

        # Special handling for Start/End
        if value == self.START:
            if self.start_pos:
                self.data[self.start_pos] = self.EMPTY
            self.start_pos = (row, col)
        elif value == self.END:
            if self.end_pos:
                self.data[self.end_pos] = self.EMPTY
            self.end_pos = (row, col)
        
        # If setting something else where start/end was
        if (row, col) == self.start_pos and value != self.START:
            self.start_pos = None
        if (row, col) == self.end_pos and value != self.END:
            self.end_pos = None

        self.data[row, col] = value

    def is_valid(self, row: int, col: int) -> bool:
        return (0 <= row < self.rows and 
                0 <= col < self.cols and 
                self.data[row, col] != self.OBSTACLE)

    def get_neighbors(self, pos: Tuple[int, int], allow_diagonal: bool = False) -> List[Tuple[int, int]]:
        r, c = pos
        neighbors = []
        
        # 4-directional (Up, Down, Left, Right)
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        if allow_diagonal:
            directions += [(1, 1), (1, -1), (-1, 1), (-1, -1)]

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if self.is_valid(nr, nc):
                neighbors.append((nr, nc))
        
        return neighbors

    def randomize_obstacles(self, density: float = 0.2):
        self.data.fill(self.EMPTY)
        self.start_pos = None
        self.end_pos = None
        
        for r in range(self.rows):
            for c in range(self.cols):
                if random.random() < density:
                    self.data[r, c] = self.OBSTACLE

    def clear(self):
        self.data.fill(self.EMPTY)
        self.start_pos = None
        self.end_pos = None
