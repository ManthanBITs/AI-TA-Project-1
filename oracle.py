# oracle.py
import heapq
from config import CONFIG

class Oracle:
    def __init__(self, grid):
        self.grid = grid
        self.size = len(grid)
        self.start = (0, 0)
        self.goal = (self.size - 1, self.size - 1)

    def solve(self):
        # Priority Queue: (Cost, Turns, Time, Lives, Pos, Path)
        # Dijkstra explores lowest cost first.
        pq = [(0, 0, 0, 2, self.start, [])]
        visited = {} # State: (Pos, Lives) -> MinCost

        while pq:
            cost, turns, time, lives, curr, path = heapq.heappop(pq)

            if curr == self.goal:
                return path

            state = (curr, lives)
            if state in visited and visited[state] <= cost: continue
            visited[state] = cost

            r, c = curr
            
            # 1. Walk (1 step)
            for dr, dc in [(0,1), (0,-1), (1,0), (-1,0)]:
                self._check_move(r+dr, c+dc, 'walk', turns, time, lives, path, pq)

            # 2. Jump (2 steps)
            for dr, dc in [(0,2), (0,-2), (2,0), (-2,0)]:
                mid_r, mid_c = r + dr//2, c + dc//2
                # Jump Rule: Cannot jump over High Wall
                if self._is_valid(mid_r, mid_c) and self.grid[mid_r][mid_c] != 'B':
                    self._check_move(r+dr, c+dc, 'jump', turns, time, lives, path, pq)
        return None

    def _is_valid(self, r, c):
        return 0 <= r < self.size and 0 <= c < self.size

    def _check_move(self, r, c, action, turns, time, lives, path, pq):
        if not self._is_valid(r, c): return
        terrain = self.grid[r][c]
        if terrain == 'B': return # Blocked

        # Logic: Calculate Damage
        damage = 1 if terrain in ['V', 'W'] else 0
        new_lives = lives - damage
        
        if new_lives <= 0: return # Dead end (literally)

        # Logic: Calculate Cost
        c_time = CONFIG['time_walk'] if action == 'walk' else CONFIG['time_jump']
        new_time = time + c_time
        new_turns = turns + 1
        
        # Survival Cost: Add penalty for damage so AI avoids it
        penalty = damage * CONFIG['damage_penalty']
        total_cost = new_time + new_turns + penalty
        
        new_path = list(path)
        new_path.append((action, (r, c)))
        
        heapq.heappush(pq, (total_cost, new_turns, new_time, new_lives, (r,c), new_path))