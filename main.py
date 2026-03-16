import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from grid_generator import GridGenerator
from oracle import Oracle
from config import CONFIG
from explainer import Explainer
import warnings
import sys
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file (if present)
load_dotenv()

# Silence warnings
logging.getLogger('matplotlib.font_manager').disabled = True
warnings.filterwarnings("ignore")

class Game:
    def __init__(self):
        self._get_user_input()
        self.explainer = Explainer()
        
    def _get_user_input(self):
        print("--- AI TERRAIN NAVIGATOR (Senior Edition) ---")
        while True:
            try:
                val = input("Enter Grid Size (8-10): ")
                self.size = int(val)
                if 8 <= self.size <= 10: break
                print("Please enter a number between 8 and 10.")
            except ValueError:
                print("Invalid number.")

    def run(self):
        print(f"\n[1] Generating Solvable {self.size}x{self.size} Map...")
        gen = GridGenerator(self.size)
        self.grid = gen.generate()
        
        print("\n[2] ARCHITECT'S SECRETS")
        print(f"    Selected Waypoints: {gen.waypoints}")
        print(f"    Intended Path ({len(gen.intended_path)} steps):")
        print(f"    {gen.intended_path}")

        print("\n[3] GENERATED GRID MATRIX")
        print("    " + " ".join([f"{i:<2}" for i in range(self.size)]))
        print("    " + "-" * (self.size * 3))
        for r in range(self.size):
            row_str = f"{r} | " + "  ".join([self.grid[r][c] for c in range(self.size)])
            print("    " + row_str)

        print("\n[4] ORACLE COMPUTATION")
        print("    Calculating optimal path...")
        oracle = Oracle(self.grid)
        self.path = oracle.solve()
        
        if not self.path:
            print("    ERROR: No survivable path found (Generator failure).")
            sys.exit(1)

        ai_steps = len(self.path)
        gen_steps = len(gen.intended_path)
        print(f"    Oracle Path Found: {ai_steps} steps")
        
        print("\n[5] PERFORMANCE COMPARISON")
        if ai_steps < gen_steps:
            print(f"    >> SUPERIOR INTELLIGENCE: AI found a shortcut! ({gen_steps - ai_steps} steps faster)")
        elif ai_steps == gen_steps:
            print(f"    >> OPTIMAL: AI matched the Architect's perfect path.")
        else:
            print(f"    >> CAUTIOUS: AI took a longer, safer route to avoid hazards.")

        input("\nPress Enter to start visualization...")
        print("Starting Animation...")
        self.visualize()

    def visualize(self):
        self.lives = 2
        self.turn = 0
        self.time_spent = 0
        self.curr = (0,0)
        self.was_damaged = False 
        self.explanation_history = [] 

        try: 
            with plt.xkcd(): self._setup_plot()
        except: 
            self._setup_plot()

    def _setup_plot(self):
        self.fig, (self.ax, self.text_ax) = plt.subplots(1, 2, figsize=(15, 8), gridspec_kw={'width_ratios': [1.5, 1]})
        self.fig.subplots_adjust(bottom=0.1, right=0.95, left=0.05)
        
        self.ax.set_title("AI Navigator", fontsize=16, fontweight='bold')
        self.ax.set_xlim(-0.5, self.size - 0.5)
        self.ax.set_ylim(self.size - 0.5, -0.5)
        self.ax.axis('off')
        
        for r in range(self.size):
            for c in range(self.size):
                sym = self.grid[r][c]
                col = CONFIG['colors'].get(sym, 'black')
                self.ax.add_patch(plt.Rectangle((c-0.45, r-0.45), 0.9, 0.9, fill=False, color='#ccc'))
                self.ax.text(c, r, sym, ha='center', va='center', fontsize=12, color=col, fontweight='bold')
        
        self.status = self.ax.text(0, -0.7, "Ready...", fontsize=12, color='blue')
        
        self.text_ax.axis('off')
        self.text_ax.set_title("Explanation Log", fontsize=14, fontweight='bold')
        
        self.explanation_text_obj = self.text_ax.text(
            0.0, 1.0, "Starting route...", ha='left', va='top', 
            fontsize=10, wrap=True, transform=self.text_ax.transAxes
        )
        
        # Added init_func=lambda: [] here to prevent double execution of move 1
        self.anim = FuncAnimation(self.fig, self._update, init_func=lambda: [], frames=len(self.path)+1, 
                                  interval=CONFIG['anim_speed'], repeat=False)
        # ... (rest of your _setup_plot code) ...

        self.anim = FuncAnimation(self.fig, self._update, init_func=lambda: [], frames=len(self.path)+1, 
                                  interval=CONFIG['anim_speed'], repeat=False)
        
        # --- NEW CODE: Force window to pop up in front ---
        fig_manager = plt.get_current_fig_manager()
        try:
            # This forces the window to the top on Windows (TkAgg backend)
            fig_manager.window.attributes('-topmost', 1)
            fig_manager.window.attributes('-topmost', 0)
            fig_manager.window.focus_force()
        except Exception:
            pass # Fails silently if using a different graphics backend
        # -------------------------------------------------

        plt.show()

    def _update(self, frame):
        if frame >= len(self.path):
            if self.lives > 0:
                total_cost = (self.turn + self.time_spent)
                final_score = total_cost / self.lives
                self.status.set_text(f"VICTORY! Score: {final_score:.1f} ")
                
                self.explanation_history.append("Goal reached!")
                visible_history = self.explanation_history[-10:]
                self.explanation_text_obj.set_text("\n\n".join(visible_history))
            return

        action, target = self.path[frame]
        r1, c1 = self.curr
        r2, c2 = target
        
        lives_before = self.lives
        time_before = self.time_spent
        turn_before = self.turn
        
        terrain = self.grid[r2][c2]
        damage = 1 if terrain in ['V', 'W'] else 0
        self.lives -= damage
        
        c_time = CONFIG['time_walk'] if action == 'walk' else CONFIG['time_jump']
        self.time_spent += c_time
        self.turn += 1
        
        if self.explainer.enabled:
            prompt = self.explainer.build_prompt(
                move_num=frame+1,
                total_moves=len(self.path),
                current_pos=self.curr,
                terrain_current=self.grid[r1][c1],
                action=action,
                target_pos=target,
                terrain_target=terrain,
                lives_before=lives_before,
                damage=damage,
                lives_after=self.lives,
                time_cost=c_time,
                turn_cost=1,
                cumulative_time=self.time_spent,
                cumulative_turns=self.turn,
                grid=self.grid
            )
            explanation = self.explainer.generate(prompt)
        else:
            explanation = "Explanations disabled."
        
        self.explanation_history.append(explanation)
        
        visible_history = self.explanation_history[-10:]
        self.explanation_text_obj.set_text("\n\n".join(visible_history))
        
        if damage > 0: col = 'red'          
        elif action == 'jump': col = '#8e44ad'
        else: col = 'black'        
            
        line_style = ':' if self.was_damaged else '-'
        conn_style = "arc3,rad=0.4" if action == 'jump' else "arc3,rad=0.0"

        self.ax.annotate("", xy=(c2, r2), xytext=(c1, r1),
                         arrowprops=dict(arrowstyle="->", color=col, 
                                         connectionstyle=conn_style, 
                                         linestyle=line_style, lw=2))
        
        status_msg = f"Turn: {self.turn} | Lives: {self.lives}"
        if damage: status_msg += " (OUCH!)"
        elif self.was_damaged: status_msg += " (Recovering...)"
        
        self.status.set_text(status_msg)
        self.curr = target
        self.was_damaged = (damage > 0)
        
        if self.lives <= 0:
            self.explanation_history.append("Agent died. Game over.")
            visible_history = self.explanation_history[-10:]
            self.explanation_text_obj.set_text("\n\n".join(visible_history))
            self.anim.event_source.stop()

if __name__ == "__main__":
    game = Game()
    game.run()