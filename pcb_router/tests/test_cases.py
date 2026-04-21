import sys
import os
# Add the project root to sys.path to allow imports from models, algorithms, etc.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from models.grid import Grid
from algorithms.dijkstra import dijkstra
from algorithms.a_star import a_star
from algorithms.dp_shortest import dp_shortest

def test_basic_path():
    grid = Grid(10, 10)
    grid.set_cell(1, 1, Grid.START)
    grid.set_cell(8, 8, Grid.END)
    
    for name, fn in [("Dijkstra", dijkstra), ("A*", a_star), ("DP", dp_shortest)]:
        path, cost, turns, duration = fn(grid)
        print(f"Algorithm: {name}")
        assert len(path) > 0, f"{name} failed to find a path"
        assert path[0] == (1, 1), f"{name} path start mismatch"
        assert path[-1] == (8, 8), f"{name} path end mismatch"

def test_no_path():
    grid = Grid(5, 5)
    grid.set_cell(0, 0, Grid.START)
    grid.set_cell(4, 4, Grid.END)
    for i in range(5):
        grid.set_cell(2, i, Grid.OBSTACLE)
    for name, fn in [("Dijkstra", dijkstra), ("A*", a_star)]:
        path, cost, turns, duration = fn(grid)
        assert len(path) == 0, f"{name} found a path through wall"

if __name__ == "__main__":
    test_basic_path()
    test_no_path()
    print("All tests passed!")
