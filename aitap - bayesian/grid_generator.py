import random
from config import CONFIG

class GridGenerator:
    def __init__(self):
        self.size = CONFIG['grid_size']
        self.magma = [[False]*self.size for _ in range(self.size)]
        self.aquifer = [[False]*self.size for _ in range(self.size)]
        self.terrain = [['']*self.size for _ in range(self.size)]
        self.path = []

    def generate(self):
        print("\n--- [1] ARCHITECT: GENERATING MAP ---")
        waypoints = self._pick_waypoints()
        print(f"Waypoints: {waypoints}")
        self.path = self._build_path_through_waypoints(waypoints)
        self._place_hazards_on_path()
        for r, c in self.path:
            if self.terrain[r][c] == '':
                self.terrain[r][c] = 'Safe'
                self.magma[r][c] = True
                self.aquifer[r][c] = True
        for r in range(self.size):
            for c in range(self.size):
                if self.terrain[r][c] == '':
                    m = random.random() < CONFIG['prior_magma']
                    a = random.random() < CONFIG['prior_aquifer']
                    self.magma[r][c] = m
                    self.aquifer[r][c] = a
                    if m and not a:
                        self.terrain[r][c] = 'Lava'
                    elif a and not m:
                        self.terrain[r][c] = 'Water'
                    elif m and a:
                        self.terrain[r][c] = 'Safe'
                    else:
                        self.terrain[r][c] = 'Wall'
        return self.terrain

    def _pick_waypoints(self):
        while True:
            # Exclude all border cells (row 0, row size-1, col 0, col size-1)
            candidates = [
                (r, c) for r in range(self.size) for c in range(self.size)
                if r not in (0, self.size-1) and c not in (0, self.size-1)
            ]
            p1, p2 = random.sample(candidates, 2)
            # Constraints: not same row/col, not adjacent
            if p1[0] != p2[0] and p1[1] != p2[1] and abs(p1[0]-p2[0]) + abs(p1[1]-p2[1]) > 1:
                return sorted([p1, p2], key=lambda p: p[0]+p[1])

    def _build_path_through_waypoints(self, waypoints):
        points = [(0,0)] + waypoints + [(self.size-1, self.size-1)]
        full_path = []
        for i in range(len(points)-1):
            segment = self._get_L_segment(points[i], points[i+1])
            full_path.extend(segment if not full_path else segment[1:])
        return full_path

    def _get_L_segment(self, start, end):
        r1, c1 = start
        r2, c2 = end
        path = [start]
        if random.random() < 0.5:
            curr_r, curr_c = r1, c1
            while curr_r != r2:
                curr_r += 1 if r2 > r1 else -1
                path.append((curr_r, curr_c))
            while curr_c != c2:
                curr_c += 1 if c2 > c1 else -1
                path.append((curr_r, curr_c))
        else:
            curr_r, curr_c = r1, c1
            while curr_c != c2:
                curr_c += 1 if c2 > c1 else -1
                path.append((curr_r, curr_c))
            while curr_r != r2:
                curr_r += 1 if r2 > r1 else -1
                path.append((curr_r, curr_c))
        return path

    def _place_hazards_on_path(self):
        to_place = ['Lava', 'Lava', 'Water', 'Water']
        candidates = []
        for i in range(1, len(self.path)-1):
            prev, curr, nxt = self.path[i-1], self.path[i], self.path[i+1]
            if prev[0] == curr[0] == nxt[0] or prev[1] == curr[1] == nxt[1]:
                candidates.append(i)
        random.shuffle(candidates)
        placed = []
        for h in to_place:
            for idx in candidates:
                if idx in placed:
                    continue
                r, c = self.path[idx]
                is_safe = True
                for p_idx in placed:
                    pr, pc = self.path[p_idx]
                    if abs(r-pr) + abs(c-pc) <= 1:
                        is_safe = False
                        break
                if is_safe:
                    self.terrain[r][c] = h
                    if h == 'Lava':
                        self.magma[r][c] = True
                        self.aquifer[r][c] = False
                    else:
                        self.magma[r][c] = False
                        self.aquifer[r][c] = True
                    placed.append(idx)
                    print(f"  > Hazard {h} placed at {self.path[idx]} (Jumpable)")
                    break