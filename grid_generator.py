# grid_generator.py
import random

class GridGenerator:
    def __init__(self, size):
        self.size = size
        self.grid = []
        self.start = (0, 0)
        self.goal = (size - 1, size - 1)
        # Public attributes for display
        self.waypoints = []
        self.intended_path = []

    def generate(self):
        # Retry loop to guarantee a valid map
        for _ in range(100):
            try:
                self._reset()
                self.waypoints = self._pick_waypoints()
                self._carve_path(self.waypoints)
                self._add_hazards() # Now checks adjacency
                self._fill_random()
                return self.grid
            except ValueError:
                continue
        raise Exception("Failed to generate valid grid (constraints too tight).")

    def _reset(self):
        self.grid = [['B' for _ in range(self.size)] for _ in range(self.size)]
        self.path_cells = []
        self.intended_path = []

    def _pick_waypoints(self):
        inner = range(1, self.size - 1)
        candidates = [(r, c) for r in inner for c in inner]
        if len(candidates) < 2: raise ValueError
        
        w1, w2 = random.sample(candidates, 2)
        if abs(w1[0]-w2[0]) + abs(w1[1]-w2[1]) <= 1: raise ValueError
        if w1[0] == w2[0] or w1[1] == w2[1]: raise ValueError
        
        return sorted([w1, w2], key=lambda p: p[0]+p[1])

    def _carve_path(self, waypoints):
        points = [self.start] + waypoints + [self.goal]
        full_path = []
        
        for i in range(len(points) - 1):
            current_obstacles = set(full_path) 
            segment = self._get_segment(points[i], points[i+1], current_obstacles)
            if not segment: raise ValueError
            
            if full_path: full_path.extend(segment[1:])
            else: full_path.extend(segment)
            
        self.path_cells = full_path
        self.intended_path = full_path
        
        for r, c in self.path_cells:
            self.grid[r][c] = 'L'

    def _get_segment(self, start, end, obstacles):
        path = [start]
        curr = start
        max_steps = self.size * 3 
        
        while curr != end:
            if len(path) > max_steps: return None
            r, c = curr
            potential_moves = []
            for dr, dc in [(0,1), (0,-1), (1,0), (-1,0)]:
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.size and 0 <= nc < self.size:
                    if (nr, nc) not in obstacles and (nr, nc) not in path:
                        potential_moves.append((nr, nc))
            
            if not potential_moves: return None
            
            potential_moves.sort(key=lambda p: abs(p[0]-end[0]) + abs(p[1]-end[1]))
            
            if random.random() < 0.7: next_step = potential_moves[0]
            else: next_step = random.choice(potential_moves)
            
            path.append(next_step)
            curr = next_step
            
        return path

    def _add_hazards(self):
        # 1. Identify valid spots (Path cells excluding Start/Goal)
        candidates = [p for p in self.path_cells if p != self.start and p != self.goal]
        
        # 2. We need exactly 4 hazards
        hazards_needed = ['V', 'V', 'W', 'W']
        placed_spots = []
        
        # Shuffle candidates to try random positions
        random.shuffle(candidates)
        
        for pos in candidates:
            if not hazards_needed: break # Done
            
            # Check Adjacency: Is 'pos' next to an existing hazard?
            r, c = pos
            neighbors = [(r+1,c), (r-1,c), (r,c+1), (r,c-1)]
            
            is_adjacent = False
            for nr, nc in neighbors:
                if (nr, nc) in placed_spots:
                    is_adjacent = True
                    break
            
            if not is_adjacent:
                # Safe to place
                placed_spots.append(pos)
                hazard_type = hazards_needed.pop()
                self.grid[r][c] = hazard_type
        
        # If we couldn't place all 4, the map is invalid -> Retry
        if hazards_needed:
            raise ValueError("Could not place non-adjacent hazards.")

    def _fill_random(self):
        opts = ['L', 'V', 'W', 'B']
        weights = [5, 30, 25, 40]
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == 'B' and (r,c) not in self.path_cells:
                    self.grid[r][c] = random.choices(opts, weights)[0]
        self.grid[0][0] = 'L'
        self.grid[self.size-1][self.size-1] = 'L'