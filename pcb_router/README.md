# PCB Track Router - DAA Paradigms Comparison

A high-fidelity PCB routing visualization tool built with Pygame to demonstrate and compare four Design & Analysis of Algorithms (DAA) paradigms.

## Features
- **Four DAA Paradigms**:
  - **Brute Force**: Recursive backtracking (exhaustive search).
  - **Greedy (Dijkstra)**: Uniform cost search with priority queue.
  - **Heuristic (A*)**: Informed search using Manhattan distance + tie-breakers.
  - **Dynamic Programming**: Bottom-up distance table filling via iterative relaxation.
- **10 Practical PCB Examples**:
  - Built-in dropdown selector with production-like routing scenarios.
  - Each example now has multiple Start/End terminal pairs (multi-net style).
  - Start/End use the same terminal color with labels like `S1/E1`, `S2/E2`.
- **Interactive GUI**:
  - Click to place Start, End, and Obstacles.
  - Multi-track overlay (all paradigms drawn together with different colors).
  - Slow-motion playback of each algorithm route reveal (fast runs are visualized over a few seconds).
  - Random obstacle generation.
  - Live algorithm animation and frontier visualization.
- **Analytics & Exports**:
  - Side-by-side practical cost comparison by paradigm.
  - Auto-generated Matplotlib graphs (Runtime vs Grid Size, Optimality).
  - Export results to PNG.

## Installation
1. Ensure Python 3.10+ is installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## How to Run
Run the main entry point:
```bash
python main.py
```

## Controls
- **Left Click**: Place current tool (Start/End/Obstacle).
- **Right Click**: Remove obstacle.
- **Dropdown**: Select one of 10 practical PCB design examples.
- **Buttons**: Select algorithm, run all tracks, clear, randomize.

## Architecture
- `models/`: Grid and Node data structures.
- `algorithms/`: Individual logic for all four paradigms.
- `utils/`: Visualizer, metrics, and plotting tools.
- `main.py`: Interaction loop and state management.

---
**Goal**: Demonstrate trade-offs between optimality and computational complexity in real-world Electrical Engineering problems.
