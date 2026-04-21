import pygame
from typing import Tuple, List, Optional
from models.grid import Grid

# Visual Constants (PCB Aesthetic)
COLOR_BG = (30, 30, 30)
COLOR_GRID = (50, 50, 55)
COLOR_OBSTACLE = (255, 60, 60)   # Sharp Red
COLOR_TERMINAL = (0, 255, 140)   # Shared terminal color for Start/End
COLOR_VISITED = (0, 150, 255, 100) # Transparent Blue
COLOR_FRONTIER = (0, 255, 255, 50) # Cyan Glow
COLOR_PATH = (0, 255, 255)       # Cyan Neon
COLOR_TEXT = (220, 220, 220)
COLOR_PANEL = (45, 45, 50)

class Visualizer:
    def __init__(self, screen: pygame.Surface, grid: Grid, cell_size: int):
        self.screen = screen
        self.grid = grid
        self.cell_size = cell_size
        
        # Calculate offsets to center grid in the left portion of the screen
        # We assume the left portion is roughly where the grid should be
        # In main.py, it's roughly width * 0.55
        # But we can just use the screen width and assume some padding
        self.offset_x = 20
        self.offset_y = 80 # Leave space for title
        
        self.marker_font = pygame.font.SysFont("Consolas", max(10, cell_size // 2), bold=True)
        self.update_surfaces()

    def update_surfaces(self):
        """Re-initializes surfaces and cache when cell_size or grid changes."""
        self.grid_surf = pygame.Surface((self.grid.cols * self.cell_size, self.grid.rows * self.cell_size), pygame.SRCALPHA)
        self._grid_cache_key = None
        self._terminal_surf = None
        self._terminal_cache_key = None

    def draw_grid(self):
        # Cache static grid/background cells and rebuild only when board data changes.
        cache_key = self.grid.data.tobytes()
        if cache_key != self._grid_cache_key:
            self._grid_cache_key = cache_key
            self.grid_surf.fill((0, 0, 0, 0))
            for r in range(self.grid.rows):
                for c in range(self.grid.cols):
                    rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
                    pygame.draw.rect(self.grid_surf, COLOR_GRID, rect, 1)
                    
                    cell_val = self.grid.data[r, c]
                    if cell_val == Grid.OBSTACLE:
                        pygame.draw.rect(self.grid_surf, COLOR_OBSTACLE, rect.inflate(-2, -2))
                    elif cell_val == Grid.START:
                        pygame.draw.rect(self.grid_surf, COLOR_TERMINAL, rect.inflate(-2, -2))
                        marker = self.marker_font.render("S", True, (0, 0, 0))
                        self.grid_surf.blit(marker, (rect.centerx - marker.get_width() // 2, rect.centery - marker.get_height() // 2))
                    elif cell_val == Grid.END:
                        pygame.draw.rect(self.grid_surf, COLOR_TERMINAL, rect.inflate(-2, -2))
                        marker = self.marker_font.render("E", True, (0, 0, 0))
                        self.grid_surf.blit(marker, (rect.centerx - marker.get_width() // 2, rect.centery - marker.get_height() // 2))

        self.screen.blit(self.grid_surf, (self.offset_x, self.offset_y))

    def draw_path(self, path: List[Tuple[int, int]], color: Tuple[int, int, int] = COLOR_PATH, max_points: Optional[int] = None):
        if not path: return
        if max_points is not None:
            if max_points <= 1:
                return
            path = path[:max_points]
        path_surf = pygame.Surface((self.grid.cols * self.cell_size, self.grid.rows * self.cell_size), pygame.SRCALPHA)
        points = [(c * self.cell_size + self.cell_size//2, r * self.cell_size + self.cell_size//2) for r, c in path]
        if len(points) > 1:
            pygame.draw.lines(path_surf, (*color, 140), False, points, 5)
            pygame.draw.lines(path_surf, color, False, points, 2)
            pygame.draw.aalines(path_surf, color, False, points)
        self.screen.blit(path_surf, (self.offset_x, self.offset_y))

    def draw_terminal_points(self, pairs: List[dict]):
        cache_key = tuple((pair["start"], pair["end"]) for pair in pairs)
        if cache_key != self._terminal_cache_key or self._terminal_surf is None:
            self._terminal_cache_key = cache_key
            self._terminal_surf = pygame.Surface((self.grid.cols * self.cell_size, self.grid.rows * self.cell_size), pygame.SRCALPHA)
            for i, pair in enumerate(pairs, start=1):
                for key, marker in (("start", f"S{i}"), ("end", f"E{i}")):
                    r, c = pair[key]
                    rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
                    pygame.draw.rect(self._terminal_surf, COLOR_TERMINAL, rect.inflate(-4, -4), border_radius=3)
                    lbl = self.marker_font.render(marker, True, (0, 0, 0))
                    self._terminal_surf.blit(lbl, (rect.centerx - lbl.get_width() // 2, rect.centery - lbl.get_height() // 2))
        self.screen.blit(self._terminal_surf, (self.offset_x, self.offset_y))

    def draw_node_state(self, pos: Tuple[int, int], state_type: str):
        r, c = pos
        rect = pygame.Rect(c * self.cell_size, r * self.cell_size, self.cell_size, self.cell_size)
        color = COLOR_VISITED if state_type == "visited" else COLOR_FRONTIER
        draw_rect = rect.move(self.offset_x, self.offset_y)
        temp_surf = pygame.Surface((self.cell_size, self.cell_size), pygame.SRCALPHA)
        temp_surf.fill(color)
        self.screen.blit(temp_surf, draw_rect)
