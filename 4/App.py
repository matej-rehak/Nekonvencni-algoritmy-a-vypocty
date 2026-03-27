import tkinter as tk
from tkinter import ttk, messagebox
import random

from GameEnviroment import GameEnvironment, DEFAULT_START, DEFAULT_CHEESE, DEFAULT_HOLES, GRID_SIZE, CELL_SIZE, \
    ACTION_NAMES
from QLearningApp import QLearningAgent


class App:

    def __init__(self, root):
        self.root = root

        # Instancni promenne pro pozice na mape
        self.start = DEFAULT_START
        self.cheese = DEFAULT_CHEESE
        self.holes = set(DEFAULT_HOLES)

        # Priznak rezimu editace
        self.edit_mode = False

        self.env = GameEnvironment(self.start, self.cheese, self.holes)
        self.agent = QLearningAgent(self.start, self.cheese, self.holes)

        self.episode_count = 0
        self.target_episodes = 0
        self.reward_history = []
        self.walker_id = None

        self._build_ui()
        self._draw_grid()
        self._create_walker()
        self.update_stats()
        self.update_q_table_display()


    def _build_ui(self):
        main_frame = tk.Frame(self.root, bg="#2B2B2B")
        main_frame.pack(fill="both", expand=True)

        left_frame = tk.Frame(main_frame, bg="#2B2B2B")
        left_frame.pack(side="left", padx=10, pady=10)

        self.canvas_border = tk.Frame(left_frame, bg="#2B2B2B", bd=3, relief="flat")
        self.canvas_border.pack()

        self.canvas = tk.Canvas(
            self.canvas_border, width=400, height=400, bg="#E8E8E8", highlightthickness=0
        )
        self.canvas.pack()

        self.edit_mode_label = tk.Label(
            left_frame, text="REZIM EDITACE", bg="#2B2B2B", fg="#FF4444",
            font=("Segoe UI", 10, "bold")
        )

        self.canvas.bind("<Button-1>", self._on_canvas_left_click)
        self.canvas.bind("<Button-3>", self._on_canvas_right_click)
        self.canvas.bind("<Button-2>", self._on_canvas_middle_click)

        self.canvas.bind("<Control-Button-1>", self._on_canvas_middle_click)

        right_frame = tk.Frame(main_frame, bg="#2B2B2B")
        right_frame.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=10)

        slider_frame = tk.LabelFrame(
            right_frame, text="Parametry", bg="#2B2B2B", fg="#D4D4D4",
            font=("Segoe UI", 9, "bold")
        )
        slider_frame.pack(fill="x", pady=(0, 5))

        self.alpha_var = tk.DoubleVar(value=0.1)
        self.gamma_var = tk.DoubleVar(value=0.9)
        self.epsilon_var = tk.DoubleVar(value=1.0)

        self._make_slider(slider_frame, "Alpha:", self.alpha_var, 0.01, 1.0, self._on_alpha)
        self._make_slider(slider_frame, "Gamma:", self.gamma_var, 0.0, 1.0, self._on_gamma)
        self._make_slider(slider_frame, "Epsilon:", self.epsilon_var, 0.0, 1.0, self._on_epsilon)

        map_frame = tk.LabelFrame(
            right_frame, text="Nastaveni mapy", bg="#2B2B2B", fg="#D4D4D4",
            font=("Segoe UI", 9, "bold")
        )
        map_frame.pack(fill="x", pady=(0, 5))

        row_start = tk.Frame(map_frame, bg="#2B2B2B")
        row_start.pack(fill="x", padx=5, pady=2)
        tk.Label(row_start, text="Start:", bg="#2B2B2B", fg="#D4D4D4",
                 font=("Segoe UI", 9), width=7, anchor="w").pack(side="left")
        self.entry_start = tk.Entry(row_start, bg="#1E1E1E", fg="#D4D4D4",
                                     insertbackground="#D4D4D4", font=("Segoe UI", 9), width=12)
        self.entry_start.pack(side="left", fill="x", expand=True)
        self.entry_start.insert(0, f"{self.start[0]},{self.start[1]}")

        row_cheese = tk.Frame(map_frame, bg="#2B2B2B")
        row_cheese.pack(fill="x", padx=5, pady=2)
        tk.Label(row_cheese, text="Syr:", bg="#2B2B2B", fg="#D4D4D4",
                 font=("Segoe UI", 9), width=7, anchor="w").pack(side="left")
        self.entry_cheese = tk.Entry(row_cheese, bg="#1E1E1E", fg="#D4D4D4",
                                      insertbackground="#D4D4D4", font=("Segoe UI", 9), width=12)
        self.entry_cheese.pack(side="left", fill="x", expand=True)
        self.entry_cheese.insert(0, f"{self.cheese[0]},{self.cheese[1]}")

        row_holes = tk.Frame(map_frame, bg="#2B2B2B")
        row_holes.pack(fill="x", padx=5, pady=2)
        tk.Label(row_holes, text="Diry:", bg="#2B2B2B", fg="#D4D4D4",
                 font=("Segoe UI", 9), width=7, anchor="w").pack(side="left")
        self.entry_holes = tk.Entry(row_holes, bg="#1E1E1E", fg="#D4D4D4",
                                     insertbackground="#D4D4D4", font=("Segoe UI", 9), width=12)
        self.entry_holes.pack(side="left", fill="x", expand=True)

        holes_str = " ".join(f"{r},{c}" for r, c in sorted(self.holes))
        self.entry_holes.insert(0, holes_str)

        btn_map_style = {"bg": "#4A6A3C", "fg": "#D4D4D4", "activebackground": "#5C8A4C",
                         "activeforeground": "#FFFFFF", "relief": "flat", "padx": 8, "pady": 4,
                         "font": ("Segoe UI", 9)}
        self.btn_apply_map = tk.Button(
            map_frame, text="Pouzit mapu", command=self._apply_map, **btn_map_style
        )
        self.btn_apply_map.pack(fill="x", padx=5, pady=(2, 5))

        self.btn_edit_mode = tk.Button(
            map_frame, text="Upravit mapu (klikani)", command=self._toggle_edit_mode,
            bg="#3C3F41", fg="#D4D4D4", activebackground="#505356",
            activeforeground="#FFFFFF", relief="flat", padx=8, pady=4,
            font=("Segoe UI", 9)
        )
        self.btn_edit_mode.pack(fill="x", padx=5, pady=(0, 5))

        btn_frame = tk.Frame(right_frame, bg="#2B2B2B")
        btn_frame.pack(fill="x", pady=5)

        btn_style = {"bg": "#3C3F41", "fg": "#D4D4D4", "activebackground": "#505356",
                      "activeforeground": "#FFFFFF", "relief": "flat", "padx": 8, "pady": 4,
                      "font": ("Segoe UI", 9)}

        self.btn_train = tk.Button(
            btn_frame, text="Trenovat 1000 epizod",
            command=self._start_training, **btn_style
        )
        self.btn_train.pack(fill="x", pady=2)

        self.btn_path = tk.Button(
            btn_frame, text="Zobrazit cestu",
            command=self._show_path, **btn_style
        )
        self.btn_path.pack(fill="x", pady=2)

        self.btn_reset = tk.Button(
            btn_frame, text="Reset",
            command=self._reset_all, **btn_style
        )
        self.btn_reset.pack(fill="x", pady=2)

        stats_frame = tk.LabelFrame(
            right_frame, text="Statistiky", bg="#2B2B2B", fg="#D4D4D4",
            font=("Segoe UI", 9, "bold")
        )
        stats_frame.pack(fill="x", pady=5)

        self.lbl_episodes = tk.Label(stats_frame, text="Epizody: 0", bg="#2B2B2B",
                                     fg="#D4D4D4", font=("Segoe UI", 9), anchor="w")
        self.lbl_episodes.pack(fill="x", padx=5)

        self.lbl_epsilon = tk.Label(stats_frame, text="Epsilon: 1.0000", bg="#2B2B2B",
                                    fg="#D4D4D4", font=("Segoe UI", 9), anchor="w")
        self.lbl_epsilon.pack(fill="x", padx=5)

        self.lbl_avg_reward = tk.Label(stats_frame, text="Avg reward: 0.00", bg="#2B2B2B",
                                       fg="#D4D4D4", font=("Segoe UI", 9), anchor="w")
        self.lbl_avg_reward.pack(fill="x", padx=5)

        self.lbl_path_len = tk.Label(stats_frame, text="Delka cesty: -", bg="#2B2B2B",
                                     fg="#D4D4D4", font=("Segoe UI", 9), anchor="w")
        self.lbl_path_len.pack(fill="x", padx=5, pady=(0, 5))

        q_frame = tk.LabelFrame(
            right_frame, text="Q-tabulka", bg="#2B2B2B", fg="#D4D4D4",
            font=("Segoe UI", 9, "bold")
        )
        q_frame.pack(fill="both", expand=True, pady=(5, 0))

        self.q_text = tk.Text(
            q_frame, bg="#1E1E1E", fg="#D4D4D4", font=("Courier New", 9),
            relief="flat", state="disabled", wrap="none"
        )
        q_scroll = ttk.Scrollbar(q_frame, orient="vertical", command=self.q_text.yview)
        self.q_text.configure(yscrollcommand=q_scroll.set)
        q_scroll.pack(side="right", fill="y")
        self.q_text.pack(fill="both", expand=True)

    def _make_slider(self, parent, label_text, var, from_, to_, callback):
        row = tk.Frame(parent, bg="#2B2B2B")
        row.pack(fill="x", padx=5, pady=2)

        lbl = tk.Label(row, text=label_text, bg="#2B2B2B", fg="#D4D4D4",
                        font=("Segoe UI", 9), width=7, anchor="w")
        lbl.pack(side="left")

        slider = ttk.Scale(row, from_=from_, to=to_, variable=var,
                           orient="horizontal", command=callback)
        slider.pack(side="left", fill="x", expand=True, padx=(0, 5))

        val_lbl = tk.Label(row, text=f"{var.get():.2f}", bg="#2B2B2B", fg="#D4D4D4",
                           font=("Segoe UI", 9), width=5, anchor="e")
        val_lbl.pack(side="right")

        if "Alpha" in label_text:
            self._alpha_val_lbl = val_lbl
        elif "Gamma" in label_text:
            self._gamma_val_lbl = val_lbl
        else:
            self._epsilon_val_lbl = val_lbl

    def _on_alpha(self, _=None):
        val = self.alpha_var.get()
        self.agent.alpha = val
        self._alpha_val_lbl.config(text=f"{val:.2f}")

    def _on_gamma(self, _=None):
        val = self.gamma_var.get()
        self.agent.gamma = val
        self._gamma_val_lbl.config(text=f"{val:.2f}")

    def _on_epsilon(self, _=None):
        val = self.epsilon_var.get()
        self.agent.epsilon = val
        self._epsilon_val_lbl.config(text=f"{val:.2f}")


    def _parse_coordinate(self, text):
        parts = text.strip().split(",")
        if len(parts) != 2:
            raise ValueError(f"Neplatny format souradnice: '{text}' (ocekavano 'r,c')")
        r, c = int(parts[0].strip()), int(parts[1].strip())
        if not (0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE):
            raise ValueError(f"Souradnice ({r},{c}) mimo rozsah 0-{GRID_SIZE - 1}")
        return (r, c)

    def _apply_map(self):
        try:
            new_start = self._parse_coordinate(self.entry_start.get())

            new_cheese = self._parse_coordinate(self.entry_cheese.get())

            holes_text = self.entry_holes.get().strip()
            new_holes = set()
            if holes_text:
                for part in holes_text.split():
                    hole = self._parse_coordinate(part)
                    new_holes.add(hole)

            if new_start == new_cheese:
                raise ValueError("Start a syr nesmi byt na stejne pozici!")

            for hole in new_holes:
                if hole == new_start:
                    raise ValueError(f"Dira ({hole[0]},{hole[1]}) je na pozici startu!")
                if hole == new_cheese:
                    raise ValueError(f"Dira ({hole[0]},{hole[1]}) je na pozici syru!")

        except ValueError as e:
            messagebox.showerror("Neplatny vstup", str(e))
            return

        self.start = new_start
        self.cheese = new_cheese
        self.holes = new_holes

        self._apply_map_changes()

    def _apply_map_changes(self):
        self.env = GameEnvironment(self.start, self.cheese, self.holes)
        self.agent.update_map(self.start, self.cheese, self.holes)
        self.agent.reset_agent()
        self.episode_count = 0
        self.reward_history = []

        self.alpha_var.set(self.agent.alpha)
        self.gamma_var.set(self.agent.gamma)
        self.epsilon_var.set(self.agent.epsilon)
        self._alpha_val_lbl.config(text=f"{self.agent.alpha:.2f}")
        self._gamma_val_lbl.config(text=f"{self.agent.gamma:.2f}")
        self._epsilon_val_lbl.config(text=f"{self.agent.epsilon:.2f}")

        self._draw_grid()
        self._create_walker()
        self.update_stats()
        self.update_q_table_display()

        self._sync_entries()

    def _sync_entries(self):
        self.entry_start.delete(0, tk.END)
        self.entry_start.insert(0, f"{self.start[0]},{self.start[1]}")

        self.entry_cheese.delete(0, tk.END)
        self.entry_cheese.insert(0, f"{self.cheese[0]},{self.cheese[1]}")

        self.entry_holes.delete(0, tk.END)
        holes_str = " ".join(f"{r},{c}" for r, c in sorted(self.holes))
        self.entry_holes.insert(0, holes_str)

    def _toggle_edit_mode(self):
        self.edit_mode = not self.edit_mode

        if self.edit_mode:
            self.canvas_border.config(bg="#FF4444", relief="solid")
            self.canvas.config(cursor="crosshair")
            self.edit_mode_label.pack(pady=(5, 0))
            self.btn_edit_mode.config(bg="#8B0000", text="Ukoncit editaci")
        else:
            self.canvas_border.config(bg="#2B2B2B", relief="flat")
            self.canvas.config(cursor="")
            self.edit_mode_label.pack_forget()
            self.btn_edit_mode.config(bg="#3C3F41", text="Upravit mapu (klikani)")

            self._apply_map_changes()

    def _get_cell_from_event(self, event):
        c = event.x // CELL_SIZE
        r = event.y // CELL_SIZE
        if 0 <= r < GRID_SIZE and 0 <= c < GRID_SIZE:
            return (r, c)
        return None

    def _on_canvas_left_click(self, event):
        if not self.edit_mode:
            return

        cell = self._get_cell_from_event(event)
        if cell is None:
            return

        if cell == self.start or cell == self.cheese:
            return

        if cell in self.holes:
            self.holes.discard(cell)
        else:
            self.holes.add(cell)

        self._draw_grid()
        self._create_walker()

    def _on_canvas_right_click(self, event):
        if not self.edit_mode:
            return

        cell = self._get_cell_from_event(event)
        if cell is None:
            return

        if cell == self.cheese:
            return

        self.holes.discard(cell)
        self.start = cell

        self._draw_grid()
        self._create_walker()

    def _on_canvas_middle_click(self, event):
        if not self.edit_mode:
            return

        cell = self._get_cell_from_event(event)
        if cell is None:
            return

        if cell == self.start:
            return

        self.holes.discard(cell)
        self.cheese = cell

        self._draw_grid()
        self._create_walker()


    def _draw_grid(self):
        self.canvas.delete("grid")

        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE

                # Barva bunky
                if (r, c) in self.holes:
                    fill = "#8B0000"
                elif (r, c) == self.cheese:
                    fill = "#FFD700"
                else:
                    fill = "#E8E8E8"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2, fill=fill, outline="#999999", tags="grid"
                )

                # Text v bunce
                cx = x1 + CELL_SIZE // 2
                cy = y1 + CELL_SIZE // 2

                if (r, c) in self.holes:
                    self.canvas.create_text(
                        cx, cy, text="O", fill="white",
                        font=("Segoe UI", 20, "bold"), tags="grid"
                    )
                elif (r, c) == self.cheese:
                    self.canvas.create_text(
                        cx, cy, text="C", fill="#333333",
                        font=("Segoe UI", 20, "bold"), tags="grid"
                    )
                elif (r, c) == self.start:
                    self.canvas.create_text(
                        cx, cy, text="\u2605", fill="#555555",
                        font=("Segoe UI", 18), tags="grid"
                    )

    def _create_walker(self):
        if self.walker_id is not None:
            self.canvas.delete(self.walker_id)

        r, c = self.start
        x = c * CELL_SIZE + CELL_SIZE // 2
        y = r * CELL_SIZE + CELL_SIZE // 2
        rad = 15
        self.walker_id = self.canvas.create_oval(
            x - rad, y - rad, x + rad, y + rad,
            fill="#2196F3", outline="#1565C0", width=2
        )

    def move_walker_to(self, pos):
        """Presune walkera na danou pozici."""
        r, c = pos
        x = c * CELL_SIZE + CELL_SIZE // 2
        y = r * CELL_SIZE + CELL_SIZE // 2
        rad = 15
        self.canvas.coords(self.walker_id, x - rad, y - rad, x + rad, y + rad)

    # --- Trenovani ---

    def _start_training(self):
        """Spusti trenink 1000 epizod v davkach."""
        self.target_episodes = self.episode_count + 1000
        self.btn_train.config(state="disabled")
        self.train_batch()

    def train_batch(self):
        BATCH_SIZE = 50

        for _ in range(BATCH_SIZE):
            state = self.env.reset()
            done = False
            total_reward = 0
            steps = 0

            while not done and steps < 200:
                s_idx = self.agent.state_to_idx(state)
                action = self.agent.choose_action(s_idx)
                next_state, reward, done = self.env.step(action)
                ns_idx = self.agent.state_to_idx(next_state)
                self.agent.update(s_idx, action, reward, ns_idx, done)
                state = next_state
                total_reward += reward
                steps += 1

            self.agent.decay_epsilon()
            self.episode_count += 1
            self.reward_history.append(total_reward)

        self.update_stats()

        if self.episode_count < self.target_episodes:
            self.root.after(10, self.train_batch)
        else:
            self.btn_train.config(state="normal")
            self.update_q_table_display()

    def _show_path(self):
        path = self.agent.get_best_path()
        self.lbl_path_len.config(text=f"Delka cesty: {len(path) - 1} kroku")
        self.move_walker_to(self.start)
        self.animate_path(path, 0)

    def animate_path(self, path, step):
        if step >= len(path):
            return
        self.move_walker_to(path[step])
        self.root.after(300, self.animate_path, path, step + 1)


    def _reset_all(self):
        self.agent.reset_agent()
        self.episode_count = 0
        self.reward_history = []

        self.alpha_var.set(self.agent.alpha)
        self.gamma_var.set(self.agent.gamma)
        self.epsilon_var.set(self.agent.epsilon)
        self._alpha_val_lbl.config(text=f"{self.agent.alpha:.2f}")
        self._gamma_val_lbl.config(text=f"{self.agent.gamma:.2f}")
        self._epsilon_val_lbl.config(text=f"{self.agent.epsilon:.2f}")

        self.move_walker_to(self.start)
        self.update_stats()
        self.update_q_table_display()


    def update_stats(self):
        self.lbl_episodes.config(text=f"Epizody: {self.episode_count}")
        self.lbl_epsilon.config(text=f"Epsilon: {self.agent.epsilon:.4f}")

        if self.reward_history:
            recent = self.reward_history[-100:]
            avg = sum(recent) / len(recent)
            self.lbl_avg_reward.config(text=f"Avg reward: {avg:.2f}")
        else:
            self.lbl_avg_reward.config(text="Avg reward: 0.00")

        self.epsilon_var.set(self.agent.epsilon)
        self._epsilon_val_lbl.config(text=f"{self.agent.epsilon:.2f}")

    def update_q_table_display(self):
        self.q_text.config(state="normal")
        self.q_text.delete("1.0", "end")

        header = f"{'Stav':<8} {'\u2191':>8} {'\u2193':>8} {'\u2190':>8} {'\u2192':>8}  {'Nejlepsi':>8}\n"
        sep = "\u2500" * 58 + "\n"
        self.q_text.insert("end", header)
        self.q_text.insert("end", sep)

        for idx in range(GRID_SIZE * GRID_SIZE):
            r = idx // GRID_SIZE
            c = idx % GRID_SIZE
            q = self.agent.q_table[idx]

            max_q = max(q)
            if max_q == 0 and all(v == 0 for v in q):
                best = "-"
            else:
                best_idx = q.index(max_q)
                best = ACTION_NAMES[best_idx]

            label = f"({r},{c})"
            if (r, c) == self.start:
                label += " \u2605"
            elif (r, c) == self.cheese:
                label += " C"
            elif (r, c) in self.holes:
                label += " O"

            line = f"{label:<8} {q[0]:>8.2f} {q[1]:>8.2f} {q[2]:>8.2f} {q[3]:>8.2f}  {best:>8}\n"
            self.q_text.insert("end", line)

        self.q_text.config(state="disabled")