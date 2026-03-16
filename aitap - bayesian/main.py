import random
import copy
from grid_generator import GridGenerator
from oracle import BayesianBrain
from visualizer import Visualizer
from config import CONFIG

def main():
    gen = GridGenerator()
    true_terrain = gen.generate()
    size = CONFIG['grid_size']
    
    print("\n--- [3] GENERATED MAP ---")
    print("   " + " ".join([f"{i:<5}" for i in range(size)]))
    for r in range(size):
        row = f"{r} |"
        for c in range(size):
            t = true_terrain[r][c]
            if t == 'Safe': row += " SAFE"
            elif t == 'Lava': row += " LAVA"
            elif t == 'Water': row += " WATR"
            else: row += " WALL"
        print(row)
    
    agent = BayesianBrain(size)
    curr = (0,0)
    lives = CONFIG['max_lives']
    
    path_history = [curr]
    belief_history = [copy.deepcopy(agent.belief)]
    sensor_logs = [{'target': curr, 'h': '-', 's': '-'}]
    life_loss_positions = []
    
    print(f"\n--- [4] MISSION START | LIVES: {lives} ---")
    steps = 0
    max_steps = 200
    
    while curr != (size-1, size-1) and steps < max_steps:
        steps += 1
        
        # 1. PLAN
        full_path, next_risk = agent.plan_path(curr, (size-1, size-1))
        if not full_path:
            print("No Path Found! Agent is stuck.")
            break
        
        next_step = full_path[1]
        
        # --------------------------------------------------------------
        # 2. SCAN STRATEGY – now includes jump‑range cells (Manhattan ≤ 2)
        # --------------------------------------------------------------
        scanned_this_step = False
        
        # --- Scan the immediate next step if risky ---
        if agent.get_risk(*next_step) > CONFIG['risk_tolerance']:
            scans_done = agent.scan_count[next_step[0]][next_step[1]]
            if scans_done < CONFIG['max_scans_per_tile']:
                print(f"Step {steps}: Scanning next step {next_step} (Risk: {int(agent.get_risk(*next_step)*100)}%) [{scans_done+1}/{CONFIG['max_scans_per_tile']}]")
                reading = _get_noisy_reading(true_terrain[next_step[0]][next_step[1]])
                agent.update_belief(next_step, reading)
                sensor_logs.append({'target': next_step, 'h': reading['thermal'], 's': reading['seismic']})
                scanned_this_step = True
            else:
                # Max scans reached – mark as blocked
                print(f"  >>> SAFETY PROTOCOL: {next_step} still dangerous after {scans_done} scans. Marking as BLOCKED.")
                agent.observe_terrain(next_step, 'Wall')
                sensor_logs.append({'target': next_step, 'h': 'BLOCK', 's': 'BLOCK'})
                scanned_this_step = True
        
        # --- Scan jump‑targets (cells at Manhattan distance 2 on the planned path) ---
        if len(full_path) >= 3:
            second_step = full_path[2]
            # Manhattan distance from current position to second_step should be 2
            if abs(second_step[0]-curr[0]) + abs(second_step[1]-curr[1]) == 2:
                if agent.get_risk(*second_step) > CONFIG['risk_tolerance']:
                    scans_done2 = agent.scan_count[second_step[0]][second_step[1]]
                    if scans_done2 < CONFIG['max_scans_per_tile']:
                        print(f"Step {steps}: Scanning jump target {second_step} (Risk: {int(agent.get_risk(*second_step)*100)}%) [{scans_done2+1}/{CONFIG['max_scans_per_tile']}]")
                        reading2 = _get_noisy_reading(true_terrain[second_step[0]][second_step[1]])
                        agent.update_belief(second_step, reading2)
                        sensor_logs.append({'target': second_step, 'h': reading2['thermal'], 's': reading2['seismic']})
                        scanned_this_step = True
                    else:
                        print(f"  >>> SAFETY PROTOCOL: Jump target {second_step} still dangerous after {scans_done2} scans. Marking as BLOCKED.")
                        agent.observe_terrain(second_step, 'Wall')
                        sensor_logs.append({'target': second_step, 'h': 'BLOCK', 's': 'BLOCK'})
                        scanned_this_step = True
        
        # --- If we performed any scan, replan on next iteration (don't move yet) ---
        if scanned_this_step:
            path_history.append(curr)   # agent stays in place
            belief_history.append(copy.deepcopy(agent.belief))
            continue
        
        # --------------------------------------------------------------
        # 3. EXECUTE MOVE (only if no risky cells ahead and we didn't scan)
        # --------------------------------------------------------------
        curr = next_step
        actual = true_terrain[curr[0]][curr[1]]
        
        if actual == 'Wall':
            print(f"Step {steps}: Attempted to move into WALL at {curr} – blocked.")
            agent.observe_terrain(curr, 'Wall')
            # revert position (can't occupy a wall)
            curr = path_history[-1]
            sensor_logs.append({'target': curr, 'h': 'WALL', 's': 'BLOCK'})
        elif actual in ['Lava', 'Water']:
            lives -= 1
            print(f"!!! CRITICAL FAIL: Stepped on {actual} at {curr}. Lives: {lives}")
            agent.observe_terrain(curr, actual)
            life_loss_positions.append((curr[0], curr[1], steps))
            # NO RETREAT – stay on the hazard cell (lives decreased)
            sensor_logs.append({'target': curr, 'h': 'HIT', 's': 'DEAD'})
            if lives == 0:
                print("GAME OVER.")
                path_history.append(curr)
                belief_history.append(copy.deepcopy(agent.belief))
                break
        else:  # Safe
            print(f"Step {steps}: Moved to {curr} (SAFE)")
            sensor_logs.append({'target': curr, 'h': 'OK', 's': 'OK'})
        
        path_history.append(curr)
        belief_history.append(copy.deepcopy(agent.belief))
    
    # Visualize
    viz = Visualizer(size, true_terrain, path_history, belief_history, sensor_logs, life_loss_positions)
    viz.run()

def _get_noisy_reading(terrain):
    s = CONFIG['sensor_specs']
    return {
        'thermal': random.random() < s['thermal'][terrain],
        'seismic': random.random() < s['seismic'][terrain]
    }

if __name__ == "__main__":
    main()