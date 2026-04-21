import itertools
import random
import sys
import time
from typing import Callable, Dict, List, Optional, Set, Tuple

import pygame

from algorithms.a_star import a_star
from algorithms.brute_force import brute_force
from algorithms.dijkstra import dijkstra
from algorithms.dp_shortest import dp_shortest
from models.grid import Grid
from utils.presets import apply_preset_to_grid, get_pcb_presets
from utils.visualizer import COLOR_BG, COLOR_OBSTACLE, COLOR_PANEL, COLOR_TERMINAL, COLOR_TEXT, Visualizer
from utils.path_utils import validate_path_no_intersection


Path = List[Tuple[int, int]]
Pair = Dict[str, Tuple[int, int]]


class App:
    def __init__(self):
        pygame.init()
        self.width, self.height = 1400, 880
        # Create standard window
        self.screen = pygame.display.set_mode((self.width, self.height))
        
        # Now that window is created, we can get actual size if it somehow changed
        self.width, self.height = pygame.display.get_window_size()
        self.clock = pygame.time.Clock()
        pygame.display.set_caption("PCB Router - Live Multi-Net No-Collision Solver")

        self.font = pygame.font.SysFont("Consolas", 17)
        self.font_small = pygame.font.SysFont("Consolas", 14)
        self.font_stats = pygame.font.SysFont("Consolas", 13)
        self.font_bold = pygame.font.SysFont("Consolas", 22, bold=True)

        self.grid_size = 20
        self.grid = Grid(self.grid_size, self.grid_size)
        
        # Proportional layout
        self.panel_x = int(self.width * 0.55)
        grid_area_w = self.panel_x - 60
        grid_area_h = self.height - 120
        self.cell_size = min(grid_area_w // self.grid.cols, grid_area_h // self.grid.rows)
        
        self.visualizer = Visualizer(self.screen, self.grid, self.cell_size)

        self.dropdown_rect = pygame.Rect(self.panel_x + 30, 95, (self.width - self.panel_x) - 60, 34)
        self.controls_start_y = int(self.height * 0.48)
        self.algo_start_y = self.controls_start_y
        self.btn_w = (self.width - self.panel_x - 90) // 2

        self.selected_tool = Grid.OBSTACLE
        self.selected_pair_index = 0
        self.current_pairs: List[Pair] = []

        self.current_paths: Dict[str, List[Path]] = {}
        self.reveal_progress: Dict[str, float] = {}
        self.stats: Dict[str, Dict[str, str]] = {}
        self.selected_display_algo: Optional[str] = None
        self.active_visual_algo: Optional[str] = None
        self.dropdown_open = False
        self.status_text = "Ready"
        self.optimal_cache: Optional[Dict[str, float]] = None

        self.algos = [
            {"label": "Brute Force", "fn": brute_force, "color": (255, 120, 120)},
            {"label": "Dijkstra", "fn": dijkstra, "color": (120, 200, 255)},
            {"label": "A*", "fn": a_star, "color": (255, 220, 120)},
            {"label": "DP Shortest", "fn": dp_shortest, "color": (130, 255, 170)},
        ]
        self.algorithm_colors = {algo["label"]: algo["color"] for algo in self.algos}

        self.buttons = [
            {"label": "Set Start on Pair", "tool": Grid.START, "color": COLOR_TERMINAL},
            {"label": "Set End on Pair", "tool": Grid.END, "color": COLOR_TERMINAL},
            {"label": "Set Obstacle", "tool": Grid.OBSTACLE, "color": COLOR_OBSTACLE},
            {"label": "Next Editable Pair", "action": "next_pair", "color": (145, 145, 155)},
            {"label": "Clear Board", "action": "clear", "color": (120, 120, 120)},
            {"label": "Random Obstacles", "action": "random", "color": (120, 120, 120)},
            {"label": "Run All (Table Refresh)", "action": "run_all", "color": (0, 205, 255)},
        ]

        self.example_presets = get_pcb_presets()
        self.selected_example_index = 0
        self.load_selected_preset(run_all=False)

    def _invalidate_solution_cache(self):
        self.current_paths = {}
        self.reveal_progress = {}
        self.stats = {}
        self.selected_display_algo = None
        self.active_visual_algo = None
        self.optimal_cache = None

    def estimate_practical_cost(self, length: float, turns: int, runtime: float, unrouted: int) -> float:
        base = (0.32 * length) + (0.85 * turns) + (55.0 * runtime)
        # Penalize unrouted nets so impossible/failed routing is reflected in practical cost.
        return base + (unrouted * 50.0)

    def _solution_valid(self, routed_count: int) -> bool:
        return routed_count == len(self.current_pairs)

    def load_selected_preset(self, run_all: bool):
        preset = self.example_presets[self.selected_example_index]
        apply_preset_to_grid(self.grid, preset)
        self.current_pairs = list(preset["pairs"])
        self.selected_pair_index = 0
        self._invalidate_solution_cache()
        self._activate_pair(self.current_pairs[0])
        self.status_text = f"Loaded {preset['name']} with {len(self.current_pairs)} track pairs."
        if run_all:
            self.run_comparison()

    def _activate_pair(self, pair: Pair):
        if self.grid.start_pos is not None:
            sr, sc = self.grid.start_pos
            if self.grid.data[sr, sc] == Grid.START:
                self.grid.data[sr, sc] = Grid.EMPTY
        if self.grid.end_pos is not None:
            er, ec = self.grid.end_pos
            if self.grid.data[er, ec] == Grid.END:
                self.grid.data[er, ec] = Grid.EMPTY

        sr, sc = pair["start"]
        er, ec = pair["end"]
        self.grid.set_cell(sr, sc, Grid.START)
        self.grid.set_cell(er, ec, Grid.END)

    def _base_obstacles(self) -> Set[Tuple[int, int]]:
        blocked: Set[Tuple[int, int]] = set()
        for r in range(self.grid.rows):
            for c in range(self.grid.cols):
                if self.grid.data[r, c] == Grid.OBSTACLE:
                    blocked.add((r, c))
        return blocked

    def _all_terminal_cells(self) -> Set[Tuple[int, int]]:
        terms: Set[Tuple[int, int]] = set()
        for pair in self.current_pairs:
            terms.add(pair["start"])
            terms.add(pair["end"])
        return terms

    def _build_routing_grid(self, blocked: Set[Tuple[int, int]], pair: Pair) -> Grid:
        sr, sc = pair["start"]
        er, ec = pair["end"]
        rg = Grid(self.grid.rows, self.grid.cols)
        for r, c in blocked:
            rg.data[r, c] = Grid.OBSTACLE
        rg.set_cell(sr, sc, Grid.START)
        rg.set_cell(er, ec, Grid.END)
        return rg

    def _process_animation_events(self):
        """Allows window interaction during long calculations without eating game events."""
        pygame.event.pump()
        for event in pygame.event.get(pygame.QUIT):
            pygame.quit()
            sys.exit()

    def _make_live_callback(self, algo_label: str, pair_idx: int, pair_total: int):
        counter = {"c": 0}

        def callback(pos, state):
            counter["c"] += 1
            if counter["c"] % 7 != 0:
                return
            self.status_text = f"{algo_label}: solving pair {pair_idx}/{pair_total} live..."
            self._process_animation_events()
            self.draw()
            self.visualizer.draw_node_state(pos, state)
            pygame.display.flip()
            self.clock.tick(60)

        return callback

    def _route_all_pairs(
        self,
        algo_label: str,
        algo_fn: Callable,
        live: bool = False,
    ) -> Tuple[List[Path], float, int, float, int]:
        """
        Routes all pairs with no track collision.
        If live=True, it uses the current order.
        If live=False (Comparison mode), it tries multiple permutations to find the best success.
        """
        if live:
            return self._run_routing_pass(self.current_pairs, algo_label, algo_fn, live=True)
        
        # In non-live comparison mode, we try a few permutations to satisfy "every start connected"
        pairs = list(self.current_pairs)
        best_res = ([], 0.0, 0, 0.0, 0)
        
        # In non-live comparison mode, we try more permutations for 3-4 tracks to ensure success
        pairs = list(self.current_pairs)
        best_res = ([], 0.0, 0, 0.0, 0)
        
        # Try up to 12 permutations for small sets (3-4 tracks), or just shuffle for large ones
        max_attempts = 12 if len(pairs) < 5 else 3
        perms = [pairs] # Always try current order first
        if len(pairs) > 1:
            if len(pairs) < 5:
                all_perms = list(itertools.permutations(pairs))
                random.shuffle(all_perms)
                perms.extend(all_perms[:max_attempts-1])
            else:
                for _ in range(max_attempts - 1):
                    shuffled = list(pairs)
                    random.shuffle(shuffled)
                    perms.append(shuffled)

        for p_order in perms:
            res = self._run_routing_pass(p_order, algo_label, algo_fn, live=False)
            if res[4] > best_res[4]: # More routed tracks is better
                best_res = res
            if best_res[4] == len(pairs): # Found perfect solution
                break
        self._activate_pair(self.current_pairs[self.selected_pair_index])
        return best_res

    def _run_routing_pass(
        self,
        pairs: List[Pair],
        algo_label: str,
        algo_fn: Callable,
        live: bool = False,
    ) -> Tuple[List[Path], float, int, float, int]:
        base_obstacles = self._base_obstacles()
        terminals = self._all_terminal_cells()
        occupied_tracks: Set[Tuple[int, int]] = set()

        all_paths: List[Path] = []
        total_length = 0.0
        total_turns = 0
        total_time = 0.0
        routed_count = 0

        pair_total = len(pairs)
        for idx, pair in enumerate(pairs, start=1):
            sr, sc = pair["start"]
            er, ec = pair["end"]
            blocked = set(base_obstacles)
            blocked.update(terminals)
            blocked.discard((sr, sc))
            blocked.discard((er, ec))
            blocked.update(occupied_tracks)

            routing_grid = self._build_routing_grid(blocked, pair)
            callback = self._make_live_callback(algo_label, idx, pair_total) if live else None
            
            # Periodically pump events to keep UI responsive even in non-live comparison mode
            if not live and idx % 1 == 0:
                self.status_text = f"Comparing {algo_label}: Pair {idx}/{pair_total}..."
                self._process_animation_events()
                self.draw()

            path, length, turns, duration = algo_fn(routing_grid, callback)

            all_paths.append(path)
            total_length += float(length)
            total_turns += int(turns)
            total_time += float(duration)

            if path:
                routed_count += 1
                for cell in path:
                    occupied_tracks.add(cell)

        return all_paths, total_length, total_turns, total_time, routed_count

    def _visual_duration(self, execution_time: float) -> float:
        if execution_time < 0.02:
            return 4.5
        if execution_time < 0.20:
            return 4.0
        return min(5.0, max(2.0, execution_time * 16.0))

    def animate_reveal(self, algo_label: str, vis_duration: float):
        self.active_visual_algo = algo_label
        self.reveal_progress[algo_label] = 0.0
        start = time.time()
        while True:
            elapsed = time.time() - start
            progress = min(1.0, elapsed / vis_duration)
            self.reveal_progress[algo_label] = progress
            self.status_text = f"Slow-mo reveal: {algo_label} ({elapsed:.1f}s / {vis_duration:.1f}s)"
            self._process_animation_events()
            self.draw()
            self.clock.tick(30)
            if progress >= 1.0:
                break
        self.reveal_progress[algo_label] = 1.0
        self.active_visual_algo = None

    def _ensure_optimal_cache(self):
        if self.optimal_cache is not None:
            return
        paths, length, turns, duration, routed = self._route_all_pairs("Dijkstra", dijkstra, live=False)
        valid = self._solution_valid(routed)
        self.optimal_cache = {
            "length": length,
            "time": duration,
            "turns": turns,
            "routed": routed,
            "valid": valid,
        }
        self.current_paths["Dijkstra"] = paths
        self.reveal_progress["Dijkstra"] = 1.0

    def run_algo(self, algo_dict):
        label = algo_dict["label"]
        fn = algo_dict["fn"]
        self.selected_display_algo = label

        self.status_text = f"Running {label} with no-collision PCB constraints..."
        paths, length, turns, duration, routed = self._route_all_pairs(label, fn, live=True)
        self.current_paths[label] = paths
        self.reveal_progress[label] = 1.0

        self._ensure_optimal_cache()
        opt_valid = bool(self.optimal_cache["valid"]) if self.optimal_cache else False
        opt_len = float(self.optimal_cache["length"]) if self.optimal_cache and opt_valid else 0.0
        valid = self._solution_valid(routed)
        gap = 0.0 if (opt_len <= 0 or not valid) else ((length - opt_len) / opt_len) * 100.0
        unrouted = len(self.current_pairs) - routed
        cost = self.estimate_practical_cost(length, turns, duration, unrouted)

        self.stats[label] = {
            "Exec": f"{duration:.4f}",
            "Len": f"{length:.1f}",
            "Opt": f"{opt_len:.1f}" if opt_valid else "NA",
            "Gap": f"{gap:.1f}" if valid and opt_valid else "NA",
            "Turns": f"{turns}",
            "Cost": f"{cost:.2f}",
            "Routed": f"{routed}/{len(self.current_pairs)}",
            "Valid": "YES" if valid else "NO",
        }

        self.animate_reveal(label, self._visual_duration(duration))
        if valid:
            self.status_text = f"{label} complete. Valid solution (all pairs connected)."
        else:
            self.status_text = f"{label} failed constraint: not all pairs were connected."

    def run_comparison(self):
        self.status_text = "Refreshing full comparison table..."
        self.current_paths = {}
        self.reveal_progress = {}
        self.stats = {}
        self.optimal_cache = None
        self._ensure_optimal_cache()
        opt_valid = bool(self.optimal_cache["valid"]) if self.optimal_cache else False
        opt_len = float(self.optimal_cache["length"]) if self.optimal_cache and opt_valid else 0.0

        for algo in self.algos:
            label = algo["label"]
            fn = algo["fn"]
            paths, length, turns, duration, routed = self._route_all_pairs(label, fn, live=False)
            self.current_paths[label] = paths
            self.reveal_progress[label] = 1.0
            valid = self._solution_valid(routed)
            gap = 0.0 if (opt_len <= 0 or not valid) else ((length - opt_len) / opt_len) * 100.0
            unrouted = len(self.current_pairs) - routed
            cost = self.estimate_practical_cost(length, turns, duration, unrouted)
            self.stats[label] = {
                "Exec": f"{duration:.4f}",
                "Len": f"{length:.1f}",
                "Opt": f"{opt_len:.1f}" if opt_valid else "NA",
                "Gap": f"{gap:.1f}" if valid and opt_valid else "NA",
                "Turns": f"{turns}",
                "Cost": f"{cost:.2f}",
                "Routed": f"{routed}/{len(self.current_pairs)}",
                "Valid": "YES" if valid else "NO",
            }

        if self.selected_display_algo is None:
            self.selected_display_algo = "Dijkstra"
        self.status_text = "Table updated. Click an algorithm button to solve live and view only that layer."

    def run(self):
        while True:
            self.handle_events()
            self.draw()
            self.clock.tick(45)

    def _cell_in_any_pair(self, cell: Tuple[int, int]) -> bool:
        for pair in self.current_pairs:
            if pair["start"] == cell or pair["end"] == cell:
                return True
        return False

    def handle_grid_click(self, mx: int, my: int, button: int):
        gx = (mx - self.visualizer.offset_x) // self.cell_size
        gy = (my - self.visualizer.offset_y) // self.cell_size
        if not (0 <= gx < self.grid.cols and 0 <= gy < self.grid.rows):
            return

        cell = (gy, gx)
        if button == 1:
            if self.selected_tool == Grid.OBSTACLE:
                if self._cell_in_any_pair(cell):
                    self.status_text = "Cannot place obstacle on a start/end terminal."
                    return
                self.grid.set_cell(gy, gx, Grid.OBSTACLE)
            elif self.selected_tool == Grid.START:
                self.current_pairs[self.selected_pair_index]["start"] = cell
            elif self.selected_tool == Grid.END:
                self.current_pairs[self.selected_pair_index]["end"] = cell

            self._activate_pair(self.current_pairs[self.selected_pair_index])
            self._invalidate_solution_cache()
            self.status_text = f"Edited pair {self.selected_pair_index + 1}. Click an algorithm to solve."

        if button == 3:
            if self._cell_in_any_pair(cell):
                self.status_text = "Terminal cells are protected. Use Start/End tools to move them."
                return
            self.grid.set_cell(gy, gx, Grid.EMPTY)
            self._invalidate_solution_cache()
            self.status_text = "Cell cleared."

    def check_dropdown_click(self, mx: int, my: int) -> bool:
        if self.dropdown_rect.collidepoint(mx, my):
            self.dropdown_open = not self.dropdown_open
            return True
        if self.dropdown_open:
            option_h = 28
            for i in range(len(self.example_presets)):
                rect = pygame.Rect(self.dropdown_rect.x, self.dropdown_rect.bottom + i * option_h, self.dropdown_rect.width, option_h)
                if rect.collidepoint(mx, my):
                    self.selected_example_index = i
                    self.dropdown_open = False
                    self.load_selected_preset(run_all=False)
                    return True
            self.dropdown_open = False
        return False

    def check_button_clicks(self, mx: int, my: int) -> bool:
        y = self.controls_start_y
        for btn in self.buttons:
            rect = pygame.Rect(self.panel_x + 30, y, 280, 38)
            if rect.collidepoint(mx, my):
                if "tool" in btn:
                    self.selected_tool = btn["tool"]
                    self.status_text = f"Tool selected: {btn['label']}"
                elif btn["action"] == "next_pair":
                    self.selected_pair_index = (self.selected_pair_index + 1) % len(self.current_pairs)
                    self._activate_pair(self.current_pairs[self.selected_pair_index])
                    self.status_text = f"Editable pair switched to {self.selected_pair_index + 1}"
                elif btn["action"] == "clear":
                    self.grid.clear()
                    self._activate_pair(self.current_pairs[self.selected_pair_index])
                    self._invalidate_solution_cache()
                    self.status_text = "Board cleared."
                elif btn["action"] == "random":
                    self.grid.randomize_obstacles(density=0.2)
                    for pair in self.current_pairs:
                        sr, sc = pair["start"]
                        er, ec = pair["end"]
                        self.grid.data[sr, sc] = Grid.EMPTY
                        self.grid.data[er, ec] = Grid.EMPTY
                    self._activate_pair(self.current_pairs[self.selected_pair_index])
                    self._invalidate_solution_cache()
                    self.status_text = "Random obstacles generated."
                elif btn["action"] == "run_all":
                    self.run_comparison()
                return True
            y += 46

        y = self.algo_start_y
        for algo in self.algos:
            rect = pygame.Rect(self.panel_x + 30 + self.btn_w + 30, y, self.btn_w, 38)
            if rect.collidepoint(mx, my):
                self.run_algo(algo)
                return True
            y += 46
        return False

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if self.check_dropdown_click(mx, my):
                    return
                if self.check_button_clicks(mx, my):
                    return
                self.handle_grid_click(mx, my, event.button)

    def draw_dropdown(self):
        pygame.draw.rect(self.screen, (60, 60, 72), self.dropdown_rect, border_radius=4)
        pygame.draw.rect(self.screen, (120, 120, 140), self.dropdown_rect, width=1, border_radius=4)
        selected_name = self.example_presets[self.selected_example_index]["name"]
        self.screen.blit(self.font.render(selected_name, True, COLOR_TEXT), (self.dropdown_rect.x + 8, self.dropdown_rect.y + 8))
        self.screen.blit(self.font.render("v" if not self.dropdown_open else "^", True, COLOR_TEXT), (self.dropdown_rect.right - 22, self.dropdown_rect.y + 8))

        if self.dropdown_open:
            option_h = 28
            options_bg = pygame.Rect(self.dropdown_rect.x, self.dropdown_rect.bottom, self.dropdown_rect.width, option_h * len(self.example_presets))
            pygame.draw.rect(self.screen, (42, 42, 54), options_bg, border_radius=4)
            for i, preset in enumerate(self.example_presets):
                rect = pygame.Rect(self.dropdown_rect.x, self.dropdown_rect.bottom + i * option_h, self.dropdown_rect.width, option_h)
                row_color = (72, 72, 88) if i == self.selected_example_index else (52, 52, 64)
                pygame.draw.rect(self.screen, row_color, rect)
                pygame.draw.rect(self.screen, (110, 110, 130), rect, width=1)
                self.screen.blit(self.font_small.render(preset["name"], True, COLOR_TEXT), (rect.x + 8, rect.y + 7))

    def draw_paths(self):
        if self.selected_display_algo is None:
            return
        path_list = self.current_paths.get(self.selected_display_algo, [])
        color = self.algorithm_colors.get(self.selected_display_algo, (0, 255, 255))
        progress = self.reveal_progress.get(self.selected_display_algo, 1.0)

        for path in path_list:
            if not path:
                continue
            if progress >= 1.0:
                self.visualizer.draw_path(path, color=color)
            else:
                points_to_show = max(2, int(len(path) * progress))
                self.visualizer.draw_path(path, color=color, max_points=points_to_show)

    def draw_stats_table(self):
        # Position table lower and make it wider to fit all columns
        left, top = self.panel_x + 20, int(self.height * 0.68)
        table_w = self.width - self.panel_x - 40
        
        # Main background container
        pygame.draw.rect(self.screen, (35, 35, 45), (left, top, table_w, self.height - top - 30), border_radius=8)
        pygame.draw.rect(self.screen, (100, 100, 120), (left, top, table_w, self.height - top - 30), width=1, border_radius=8)
        
        self.screen.blit(self.font.render("Detailed Solver Comparison Metrics", True, (120, 245, 180)), (left + 15, top + 12))
        
        # Table Header
        hdr = "Algo          ExecTime  Len    OptLen Gap%   Routed   Valid"
        self.screen.blit(self.font_stats.render(hdr, True, (210, 210, 210)), (left + 15, top + 42))
        pygame.draw.line(self.screen, (80, 80, 100), (left + 15, top + 60), (left + table_w - 15, top + 60), 1)

        y = top + 70
        for algo in self.algos:
            name = algo["label"]
            row = self.stats.get(name)
            if row is None:
                continue
                
            selected = (name == self.selected_display_algo)
            # Create a "box" for each row as requested
            row_rect = pygame.Rect(left + 10, y - 2, table_w - 20, 28)
            bg_color = (60, 60, 80) if selected else (45, 45, 58)
            pygame.draw.rect(self.screen, bg_color, row_rect, border_radius=4)
            if selected:
                pygame.draw.rect(self.screen, algo["color"], row_rect, width=1, border_radius=4)
                
            # Vertical indicator
            pygame.draw.rect(self.screen, algo["color"], (left + 10, y - 2, 4, 28), border_radius=2)
            
            # Formatted text with more generous spacing for wider table
            display_name = name[:13]
            text = f"{display_name:13} {row['Exec']:>8}s {row['Len']:>6} {row['Opt']:>6} {row['Gap']:>5}% {row['Routed']:>8} {row['Valid']:>5}"
            self.screen.blit(self.font_stats.render(text, True, COLOR_TEXT), (left + 20, y + 4))
            y += 32

        # Summary line at bottom
        y += 6
        active_algo = self.selected_display_algo if self.selected_display_algo else "None"
        row = self.stats.get(active_algo)
        if row:
            summary = f"Active [{active_algo}]: Total Turns = {row['Turns']} | Complexity Cost = {row['Cost']}"
            self.screen.blit(self.font_stats.render(summary, True, (178, 178, 188)), (left + 15, y))

    def draw(self):
        self.screen.fill(COLOR_BG)
        title_lbl = self.font_bold.render("PCB ROUTER - LIVE SOLVE", True, (0, 245, 235))
        self.screen.blit(title_lbl, (20, 20))
        self.visualizer.draw_grid()
        self.draw_paths()
        if self.current_pairs:
            self.visualizer.draw_terminal_points(self.current_pairs)

        pygame.draw.rect(self.screen, COLOR_PANEL, (self.panel_x, 0, self.width - self.panel_x, self.height))
        self.screen.blit(self.font_bold.render("Select PCB Example", True, (255, 210, 90)), (self.panel_x + 30, 62))
        self.draw_dropdown()

        desc = self.example_presets[self.selected_example_index]["description"]
        self.screen.blit(self.font_small.render(desc, True, (185, 185, 195)), (self.panel_x + 30, 136))
        self.screen.blit(self.font_small.render(f"Active Pair: {self.selected_pair_index + 1}/{len(self.current_pairs)}", True, (160, 230, 255)), (self.panel_x + 30, 158))
        shown = self.selected_display_algo if self.selected_display_algo else "None"
        self.screen.blit(self.font_small.render(f"Shown Layer: {shown}", True, (255, 220, 120)), (self.panel_x + 30, 178))
        self.screen.blit(self.font_small.render("Constraint: Tracks never intersect each other.", True, (255, 170, 170)), (self.panel_x + 30, 198))
        self.screen.blit(self.font_small.render("Blue squares = explored search cells (not final tracks).", True, (150, 190, 255)), (self.panel_x + 30, 218))

        y = self.controls_start_y
        for btn in self.buttons:
            rect = pygame.Rect(self.panel_x + 30, y, self.btn_w, 38)
            is_active = ("tool" in btn and self.selected_tool == btn["tool"])
            pygame.draw.rect(self.screen, btn["color"], rect, 3 if is_active else 1, border_radius=5)
            lbl = self.font.render(btn["label"], True, COLOR_TEXT)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))
            y += 46

        self.screen.blit(self.font.render("Click Algorithm To Solve Live", True, (120, 245, 180)), (self.panel_x + 30 + self.btn_w + 30, self.algo_start_y - 30))
        y = self.algo_start_y
        for algo in self.algos:
            rect = pygame.Rect(self.panel_x + 30 + self.btn_w + 30, y, self.btn_w, 38)
            fill = (80, 80, 100) if self.selected_display_algo == algo["label"] else (64, 64, 78)
            pygame.draw.rect(self.screen, fill, rect, border_radius=5)
            pygame.draw.rect(self.screen, algo["color"], rect, 2, border_radius=5)
            lbl = self.font.render(algo["label"], True, COLOR_TEXT)
            self.screen.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))
            y += 46

        self.draw_stats_table()
        status_y = self.height - 34
        self.screen.blit(self.font_small.render(self.status_text, True, (165, 220, 255)), (self.panel_x + 30, status_y))
        pygame.display.flip()


if __name__ == "__main__":
    App().run()
