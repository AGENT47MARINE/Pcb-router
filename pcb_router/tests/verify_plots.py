from models.grid import Grid
from algorithms.dijkstra import dijkstra
from algorithms.a_star import a_star
from algorithms.dp_shortest import dp_shortest
from algorithms.brute_force import brute_force
from utils.plots import generate_comparison_plots
import os

def run_headless_comparison():
    grid = Grid(20, 20)
    grid.set_cell(1, 1, Grid.START)
    grid.set_cell(18, 18, Grid.END)
    # Random obstacles
    grid.randomize_obstacles(0.2)
    
    results = {'names': [], 'times': [], 'lengths': [], 'turns': []}
    algos = [
        ("Brute Force", brute_force),
        ("Dijkstra", dijkstra),
        ("A*", a_star),
        ("DP", dp_shortest)
    ]
    
    for name, fn in algos:
        path, cost, turns, duration = fn(grid)
        results['names'].append(name)
        results['times'].append(duration)
        results['lengths'].append(cost)
        results['turns'].append(turns)
        print(f"Algorithm: {name} | Time: {duration:.4f}s | Cost: {cost}")

    generate_comparison_plots(results, export_path="pcb_router/assets/comparison.png")
    if os.path.exists("pcb_router/assets/comparison.png"):
        print("Comparison plot generated successfully.")
    else:
        print("Failed to generate plot.")

if __name__ == "__main__":
    run_headless_comparison()
