import matplotlib.pyplot as plt
import numpy as np
import os

def generate_comparison_plots(results: dict, export_path: str = "assets/comparison.png"):
    """
    results: {
        'names': ['Brute Force', 'Dijkstra', 'A*', 'DP'],
        'times': [0.1, 0.05, 0.01, 0.2],
        'lengths': [15, 12, 12, 12],
        'turns': [5, 4, 3, 4]
    }
    """
    # Ensure asset dir exists relative to project root
    asset_dir = os.path.dirname(export_path)
    if asset_dir and not os.path.exists(asset_dir):
        os.makedirs(asset_dir)

    plt.style.use('dark_background')
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    
    names = results['names']
    colors = ['#ff5555', '#55ff55', '#55ffff', '#ffff55']

    ax1.bar(names, results['times'], color=colors, alpha=0.8)
    ax1.set_title("Execution Time (s)")
    ax1.set_ylabel("Time")
    ax1.grid(axis='y', linestyle='--', alpha=0.3)

    ax2.bar(names, results['lengths'], color=colors, alpha=0.8)
    ax2.set_title("Path Length (units)")
    ax2.set_ylabel("Length")
    ax2.grid(axis='y', linestyle='--', alpha=0.3)

    plt.tight_layout()
    plt.savefig(export_path)
    plt.close()
