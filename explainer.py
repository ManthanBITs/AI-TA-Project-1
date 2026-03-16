# explainer.py
from config import CONFIG

class Explainer:
    def __init__(self):
        self.enabled = CONFIG.get('explain_enabled', True)

    def generate(self, prompt):
        # Returns the generated string directly (no API required)
        if not self.enabled:
            return "Explanations disabled."
        return prompt

    def build_prompt(self, move_num, total_moves, current_pos, terrain_current, action, target_pos, terrain_target, lives_before, damage, lives_after, time_cost, turn_cost, cumulative_time, cumulative_turns, grid):
        r1, c1 = current_pos
        r2, c2 = target_pos
        
        # Determine direction
        if r2 > r1: dir_str = "Down"
        elif r2 < r1: dir_str = "Up"
        elif c2 > c1: dir_str = "Right"
        else: dir_str = "Left"

        move_type = "Walked" if "walk" in action.lower() else "Jumped"
        
        # Look at adjacent tiles to explain what was avoided
        rows = len(grid)
        cols = len(grid[0])
        hazards_avoided = []
        
        for dr, dc, d_name in [(1,0,"Down"), (-1,0,"Up"), (0,1,"Right"), (0,-1,"Left")]:
            nr, nc = r1 + dr, c1 + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                tile = grid[nr][nc]
                if tile in ['V', 'W', 'B'] and d_name != dir_str:
                    name = "Volcano" if tile == 'V' else "Water" if tile == 'W' else "Wall"
                    hazards_avoided.append(f"{name} ({d_name})")

        avoid_text = ""
        if hazards_avoided:
            avoid_text = f" Avoided: {', '.join(hazards_avoided)}."

        reasoning = "Progressing toward goal."
        if move_type == "Jumped":
            reasoning = "Jumped to cover distance quickly or bypass a penalty."
        elif damage > 0:
            reasoning = "Took intentional damage because it was the fastest route."
        
        return f"Move {move_num}: {move_type} {dir_str} to {target_pos}. {reasoning}{avoid_text}"