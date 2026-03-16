import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.patches import FancyArrowPatch, Rectangle
import logging
import warnings
from config import CONFIG

logging.getLogger('matplotlib.font_manager').disabled = True
warnings.filterwarnings("ignore")

class Visualizer:
    def __init__(self, size, true_terrain, history, belief_history, sensor_logs, life_loss_positions):
        self.size = size
        self.true_terrain = true_terrain
        self.history = history
        self.belief_history = belief_history
        self.sensor_logs = sensor_logs
        self.life_loss_positions = life_loss_positions   # list of (r, c, step)
        
    def run(self):
        # Create two subplots: left = belief, right = ground truth
        self.fig, (self.ax_belief, self.ax_truth) = plt.subplots(1, 2, figsize=(16, 8))
        self.anim = FuncAnimation(self.fig, self._update, frames=len(self.belief_history),
                                  interval=CONFIG['anim_speed'], repeat=False)
        plt.tight_layout()
        plt.show()

    def _update(self, frame):
        # Clear both axes
        self.ax_belief.clear()
        self.ax_truth.clear()
        
        # Set limits and turn off axes
        for ax in (self.ax_belief, self.ax_truth):
            ax.set_xlim(-0.5, self.size - 0.5)
            ax.set_ylim(self.size - 0.5, -0.5)
            ax.axis('off')
        
        # Data for current frame
        curr_pos = self.history[frame]
        curr_belief = self.belief_history[frame]
        log = self.sensor_logs[frame]
        
        # ------------------------------------------------------------
        # LEFT PANEL: BELIEF MAP
        # ------------------------------------------------------------
        for r in range(self.size):
            for c in range(self.size):
                probs = curr_belief[r][c]
                p_lava = probs['Lava']
                p_water = probs['Water']
                p_safe = probs['Safe']
                
                if p_lava > 0.4:
                    col = CONFIG['colors']['lava']
                    alpha = min(1.0, p_lava + 0.2)
                elif p_water > 0.4:
                    col = CONFIG['colors']['water']
                    alpha = min(1.0, p_water + 0.2)
                elif p_safe > 0.5:
                    col = CONFIG['colors']['safe']
                    alpha = p_safe
                else:
                    col = CONFIG['colors']['unknown']
                    alpha = 0.3
                
                rect = Rectangle((c-0.5, r-0.5), 1, 1, color=col, alpha=alpha)
                self.ax_belief.add_patch(rect)
                
                # Risk percentage
                risk = int((p_lava + p_water) * 100)
                self.ax_belief.text(c, r, f"{risk}%", ha='center', va='center', fontsize=8)
        
        # Highlight scanned cell (yellow border)
        if log['target']:
            tr, tc = log['target']
            self.ax_belief.add_patch(Rectangle((tc-0.5, tr-0.5), 1, 1, fill=False, edgecolor='yellow', lw=3))
            # Display sensor readings inside the cell
            h_val = log['h'] if isinstance(log['h'], str) else f"{int(log['h'])}"
            s_val = log['s'] if isinstance(log['s'], str) else f"{int(log['s'])}"
            self.ax_belief.text(tc, tr-0.2, f"T:{h_val}", ha='center', va='center', fontsize=9, fontweight='bold', color='black')
            self.ax_belief.text(tc, tr+0.2, f"S:{s_val}", ha='center', va='center', fontsize=9, fontweight='bold', color='black')
        
        # Agent position
        self.ax_belief.plot(curr_pos[1], curr_pos[0], 'ko', markersize=15)
        
        # Draw path arrows (walk=blue, jump=orange) on belief map
        for i in range(1, len(self.history[:frame+1])):
            prev = self.history[i-1]
            cur = self.history[i]
            dr = cur[0] - prev[0]
            dc = cur[1] - prev[1]
            # Determine if walk or jump
            if abs(dr) + abs(dc) == 1:
                color = 'blue'
                style = 'simple'   # straight arrow
            else:  # jump (distance 2)
                color = 'orange'
                style = 'simple'
            # Hand-drawn effect: add a slight curve
            arrow = FancyArrowPatch((prev[1], prev[0]), (cur[1], cur[0]),
                                    arrowstyle='-|>', mutation_scale=20,
                                    color=color, linewidth=2, linestyle='-',
                                    connectionstyle="arc3,rad=0.1")  # rad gives slight curve
            self.ax_belief.add_patch(arrow)
        
        # Mark life loss positions with a red X (if they occurred up to this frame)
        for (lr, lc, step) in self.life_loss_positions:
            if step <= frame:
                self.ax_belief.text(lc, lr, '✗', fontsize=20, ha='center', va='center',
                                    color='red', fontweight='bold')
        
        self.ax_belief.set_title(f"Step {frame} – Belief & Path", fontsize=12, fontweight='bold')
        
        # ------------------------------------------------------------
        # RIGHT PANEL: GROUND TRUTH
        # ------------------------------------------------------------
        for r in range(self.size):
            for c in range(self.size):
                t = self.true_terrain[r][c]
                if t == 'Lava':    color = CONFIG['colors']['lava']; alpha = 1.0
                elif t == 'Water': color = CONFIG['colors']['water']; alpha = 1.0
                elif t == 'Safe':  color = CONFIG['colors']['safe']; alpha = 1.0
                else:              color = CONFIG['colors']['unknown']; alpha = 1.0
                
                rect = Rectangle((c-0.5, r-0.5), 1, 1, color=color, alpha=alpha)
                self.ax_truth.add_patch(rect)
                # Label the terrain
                label = t[0]  # L, W, S, A (for Wall we use 'W'? but conflict with Water) -> use 'Wa'? Let's use full initial.
                if t == 'Wall': label = 'Wl'
                elif t == 'Water': label = 'Wa'
                elif t == 'Lava': label = 'La'
                elif t == 'Safe': label = 'Sa'
                self.ax_truth.text(c, r, label, ha='center', va='center', fontsize=10, fontweight='bold')
        
        # Also show the agent's path on ground truth (for reference)
        # Only draw the path that has been traversed so far
        for i in range(1, len(self.history[:frame+1])):
            prev = self.history[i-1]
            cur = self.history[i]
            dr = cur[0] - prev[0]
            dc = cur[1] - prev[1]
            if abs(dr) + abs(dc) == 1:
                color = 'blue'
            else:
                color = 'orange'
            arrow = FancyArrowPatch((prev[1], prev[0]), (cur[1], cur[0]),
                                    arrowstyle='-|>', mutation_scale=20,
                                    color=color, linewidth=2, linestyle='-',
                                    connectionstyle="arc3,rad=0.1")
            self.ax_truth.add_patch(arrow)
        
        # Mark current agent position on ground truth
        self.ax_truth.plot(curr_pos[1], curr_pos[0], 'ko', markersize=15)
        
        # Mark life loss positions on ground truth as well
        for (lr, lc, step) in self.life_loss_positions:
            if step <= frame:
                self.ax_truth.text(lc, lr, '✗', fontsize=20, ha='center', va='center',
                                   color='red', fontweight='bold')
        
        self.ax_truth.set_title("Ground Truth", fontsize=12, fontweight='bold')