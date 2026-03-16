def plan_path(self, start, goal):
    """Dijkstra (uniform cost) – no heuristic, guarantees optimal path."""
    open_set = []
    heapq.heappush(open_set, (0, start, []))   # (cost, position, path)
    visited = {start: 0}

    while open_set:
        cost, curr, path = heapq.heappop(open_set)
        if curr == goal:
            full_path = path + [curr]
            risk = self.get_risk(full_path[1][0], full_path[1][1]) if len(full_path) > 1 else 0
            return full_path, risk

        r, c = curr
        for dr, dc, move_cost in [
            (0, 1, CONFIG['cost_walk']), (0, -1, CONFIG['cost_walk']),
            (1, 0, CONFIG['cost_walk']), (-1, 0, CONFIG['cost_walk']),
            (0, 2, CONFIG['cost_jump']), (0, -2, CONFIG['cost_jump']),
            (2, 0, CONFIG['cost_jump']), (-2, 0, CONFIG['cost_jump'])
        ]:
            nr, nc = r + dr, c + dc
            if not (0 <= nr < self.size and 0 <= nc < self.size):
                continue
            if self.is_blocked(nr, nc):
                continue

            risk = self.get_risk(nr, nc)
            new_cost = cost + move_cost + risk * CONFIG['penalty_death']
            if (nr, nc) not in visited or new_cost < visited[(nr, nc)]:
                visited[(nr, nc)] = new_cost
                heapq.heappush(open_set, (new_cost, (nr, nc), path + [curr]))
    return None, 1.0