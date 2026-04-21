from typing import Dict, List, Tuple

from models.grid import Grid


Point = Tuple[int, int]


def _line_obstacles(row: int, c_start: int, c_end: int, gap_col: int) -> List[Point]:
    points: List[Point] = []
    for c in range(c_start, c_end + 1):
        if c != gap_col:
            points.append((row, c))
    return points


def _column_obstacles(col: int, r_start: int, r_end: int, gap_row: int) -> List[Point]:
    points: List[Point] = []
    for r in range(r_start, r_end + 1):
        if r != gap_row:
            points.append((r, col))
    return points


def get_pcb_presets() -> List[Dict]:
    presets: List[Dict] = [
        {
            "name": "Example 1: Direct Power Rail",
            "description": "Simple long route with one bottleneck near the regulator.",
            "pairs": [
                {"start": (2, 2), "end": (17, 17)},
                {"start": (2, 17), "end": (17, 2)},
            ],
            "obstacles": _line_obstacles(9, 1, 18, 12),
        },
        {
            "name": "Example 2: Clock Escape Routing",
            "description": "Clock net escaping around a dense mid-board zone.",
            "pairs": [
                {"start": (1, 10), "end": (18, 10)},
                {"start": (3, 3), "end": (16, 16)},
            ],
            "obstacles": (
                _column_obstacles(8, 2, 17, 5)
                + _column_obstacles(12, 2, 17, 14)
                + _line_obstacles(10, 8, 12, 10)
            ),
        },
        {
            "name": "Example 3: Connector To MCU",
            "description": "I/O connector route with two constrained channels.",
            "pairs": [
                {"start": (3, 1), "end": (16, 18)},
                {"start": (1, 9), "end": (18, 9)},
            ],
            "obstacles": (
                _line_obstacles(6, 3, 17, 14)
                + _line_obstacles(13, 2, 16, 5)
                + _column_obstacles(10, 6, 13, 9)
            ),
        },
        {
            "name": "Example 4: Sensor Trace Shielded",
            "description": "Sensitive analog route around shielding copper.",
            "pairs": [
                {"start": (18, 2), "end": (2, 17)},
                {"start": (17, 6), "end": (2, 12)},
            ],
            "obstacles": (
                _line_obstacles(5, 4, 16, 8)
                + _line_obstacles(15, 4, 16, 12)
                + _column_obstacles(4, 5, 15, 10)
                + _column_obstacles(16, 5, 15, 7)
            ),
        },
        {
            "name": "Example 5: Differential Pair Region",
            "description": "Route around keep-out region used by differential pairs.",
            "pairs": [
                {"start": (2, 6), "end": (17, 13)},
                {"start": (2, 13), "end": (17, 6)},
            ],
            "obstacles": (
                _line_obstacles(8, 5, 14, 9)
                + _line_obstacles(11, 5, 14, 10)
                + _column_obstacles(5, 8, 11, 9)
                + _column_obstacles(14, 8, 11, 10)
            ),
        },
        {
            "name": "Example 6: High Current Bypass",
            "description": "Thicker current path modeled as turn-sensitive cost zone.",
            "pairs": [
                {"start": (1, 1), "end": (18, 18)},
                {"start": (1, 18), "end": (18, 1)},
            ],
            "obstacles": (
                _column_obstacles(6, 1, 16, 13)
                + _column_obstacles(13, 3, 18, 8)
                + _line_obstacles(3, 6, 13, 7)
            ),
        },
        {
            "name": "Example 7: RF Module Isolation",
            "description": "RF keep-out island forcing long but cleaner routes.",
            "pairs": [
                {"start": (9, 1), "end": (9, 18)},
                {"start": (1, 9), "end": (18, 9)},
            ],
            "obstacles": (
                _line_obstacles(7, 6, 13, 10)
                + _line_obstacles(11, 6, 13, 8)
                + _column_obstacles(6, 7, 11, 9)
                + _column_obstacles(13, 7, 11, 9)
            ),
        },
        {
            "name": "Example 8: USB Data Path",
            "description": "Narrow lanes between mounting holes and components.",
            "pairs": [
                {"start": (2, 15), "end": (17, 3)},
                {"start": (2, 3), "end": (17, 15)},
            ],
            "obstacles": (
                _column_obstacles(9, 1, 17, 4)
                + _line_obstacles(12, 3, 15, 11)
                + _line_obstacles(5, 4, 14, 7)
            ),
        },
        {
            "name": "Example 9: ADC Front-End",
            "description": "Analog front-end net with blocked noisy core area.",
            "pairs": [
                {"start": (16, 1), "end": (1, 16)},
                {"start": (18, 6), "end": (2, 14)},
            ],
            "obstacles": (
                _line_obstacles(9, 3, 16, 7)
                + _column_obstacles(11, 4, 16, 12)
                + _line_obstacles(4, 7, 13, 10)
            ),
        },
        {
            "name": "Example 11: FPGA High-Density Breakout",
            "description": "Three tracks escaping a tight central core with multiple bottlenecks.",
            "pairs": [
                {"start": (1, 1), "end": (18, 18)},
                {"start": (1, 18), "end": (18, 1)},
                {"start": (9, 2), "end": (9, 17)},
            ],
            "obstacles": (
                _line_obstacles(4, 4, 15, 8)
                + _line_obstacles(14, 4, 15, 12)
                + _column_obstacles(7, 4, 15, 9)
                + _column_obstacles(12, 4, 15, 12)
            ),
        },
        {
            "name": "Example 12: Quad-Channel Signal Bus",
            "description": "Four parallel-ish tracks navigating around symmetrical mounting keep-outs.",
            "pairs": [
                {"start": (2, 2), "end": (17, 17)},
                {"start": (2, 17), "end": (17, 2)},
                {"start": (3, 10), "end": (16, 10)},
                {"start": (10, 3), "end": (10, 16)},
            ],
            "obstacles": (
                # Four corner "mounting holes"
                _line_obstacles(5, 5, 6, -1) + _line_obstacles(5, 13, 14, -1)
                + _column_obstacles(5, 5, 6, -1) + _column_obstacles(14, 5, 6, -1)
                + _line_obstacles(14, 5, 6, -1) + _line_obstacles(14, 13, 14, -1)
                + _column_obstacles(5, 13, 14, -1) + _column_obstacles(14, 13, 14, -1)
                # Middle keepout
                + [(9, 9), (9, 10), (10, 9), (10, 10)]
            ),
        },
    ]
    return presets


def apply_preset_to_grid(grid: Grid, preset: Dict):
    grid.clear()
    for r, c in preset["obstacles"]:
        grid.set_cell(r, c, Grid.OBSTACLE)
    
    # Visually mark all starts and ends on the grid (though main.py uses its own pairs list for routing)
    for i, pair in enumerate(preset["pairs"]):
        sr, sc = pair["start"]
        er, ec = pair["end"]
        # Only the first one is the "primary" one for the grid singleton if logic depends on it,
        # but for visualization we want to see them all.
        if i == 0:
            grid.set_cell(sr, sc, Grid.START)
            grid.set_cell(er, ec, Grid.END)
        else:
            # We don't want to overwrite start_pos/end_pos unless we have multi-start support in Grid class.
            # For now, let's just make sure the cells are NOT obstacles or empty if they are terminals.
            # The visualizer draws labels S1, E1 anyway from main.py's current_pairs.
            pass
