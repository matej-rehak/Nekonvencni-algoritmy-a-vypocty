import tkinter as tk
from tkinter import messagebox
import numpy as np
import random
from HopfieldNetwork import HopfieldNetwork

GRID = 12
CELL = 42
PAD  = 6

def grid_to_vec(cells):
    return np.array([1 if c == 1 else -1 for c in cells], dtype=float)

def vec_to_cells(vec):
    return [1 if v >= 0 else 0 for v in vec]

class HopfieldApp:
    C_BG      = "#1e1e2e"
    C_PANEL   = "#2a2a3e"
    C_CELL_ON = "#cba6f7"
    C_CELL_OFF= "#313244"
    C_GRID    = "#45475a"
    C_TEXT    = "#cdd6f4"
    C_ACCENT  = "#89b4fa"
    C_GREEN   = "#a6e3a1"
    C_RED     = "#f38ba8"
    C_YELLOW  = "#f9e2af"

    def __init__(self, root):
        self.root = root
        self.root.title("Hopfieldova síť")
        self.root.configure(bg=self.C_BG)
        self.root.resizable(False, False)

        self.net = HopfieldNetwork(GRID * GRID)
        self.saved_patterns = []   # seznam vektorů {-1,1}
        self.cells = [0] * (GRID * GRID)   # aktuální mřížka (0/1)

        self._build_ui()


    def _build_ui(self):
        tk.Label(self.root,
                 bg=self.C_BG, fg=self.C_ACCENT,
                 font=("Segoe UI", 16, "bold")).pack(pady=(14, 0))
        tk.Label(self.root,
                 bg=self.C_BG, fg=self.C_TEXT,
                 font=("Segoe UI", 9)).pack(pady=(2, 8))

        main = tk.Frame(self.root, bg=self.C_BG)
        main.pack(padx=16, pady=4)

        left = tk.Frame(main, bg=self.C_PANEL, bd=0,
                        highlightbackground=self.C_GRID, highlightthickness=2)
        left.pack(side=tk.LEFT, padx=(0, 16))

        canvas_w = GRID * CELL + (GRID + 1) * PAD
        canvas_h = canvas_w
        self.canvas = tk.Canvas(left, width=canvas_w, height=canvas_h,
                                bg=self.C_PANEL, highlightthickness=0)
        self.canvas.pack(padx=8, pady=8)

        self.canvas.bind("<Button-1>",        self._on_click_left)
        self.canvas.bind("<B1-Motion>",       self._on_click_left)
        self.canvas.bind("<Button-3>",        self._on_click_right)
        self.canvas.bind("<B3-Motion>",       self._on_click_right)

        self.rects = []
        for r in range(GRID):
            for c in range(GRID):
                x0 = PAD + c * (CELL + PAD)
                y0 = PAD + r * (CELL + PAD)
                x1 = x0 + CELL
                y1 = y0 + CELL
                rid = self.canvas.create_rectangle(
                    x0, y0, x1, y1,
                    fill=self.C_CELL_OFF, outline=self.C_GRID, width=1)
                self.rects.append(rid)

        right = tk.Frame(main, bg=self.C_BG)
        right.pack(side=tk.LEFT, anchor=tk.N)

        self._section(right, "VZORY")
        self._btn(right, "Uložit vzor",           self._save_pattern,  self.C_GREEN)
        self._btn(right, "Zobrazit uložené vzory", self._show_patterns, self.C_ACCENT)

        self._section(right, "OBNOVA")
        self._btn(right, "Opravit – Synchronně",   self._repair_sync,   self.C_YELLOW)
        self._btn(right, "Opravit – Asynchronně",  self._repair_async,  self.C_YELLOW)

        self._section(right, "ZBYTEK")
        self._btn(right, "Vymazat mřížku",          self._clear_grid,    self.C_TEXT)

        self.status_var = tk.StringVar(value="Žádný vzor neuložen.")
        tk.Label(self.root, textvariable=self.status_var,
                 bg=self.C_BG, fg=self.C_TEXT,
                 font=("Segoe UI", 9), wraplength=480).pack(pady=8)

    def _section(self, parent, text):
        tk.Label(parent, text=text,
                 bg=self.C_BG, fg=self.C_GRID,
                 font=("Segoe UI", 8, "bold")).pack(pady=(12, 2), anchor=tk.W)

    def _btn(self, parent, text, cmd, color):
        tk.Button(parent, text=text, command=cmd,
                  bg=self.C_PANEL, fg=color,
                  activebackground=color, activeforeground=self.C_BG,
                  font=("Segoe UI", 10), width=24, bd=0,
                  cursor="hand2", pady=6,
                  relief=tk.FLAT).pack(pady=3, fill=tk.X)


    def _cell_at(self, event):
        col = event.x // (CELL + PAD)
        row = event.y // (CELL + PAD)
        if 0 <= row < GRID and 0 <= col < GRID:
            return row * GRID + col
        return None

    def _on_click_left(self, event):
        idx = self._cell_at(event)
        if idx is not None:
            self.cells[idx] = 1
            self._redraw_cell(idx)

    def _on_click_right(self, event):
        idx = self._cell_at(event)
        if idx is not None:
            self.cells[idx] = 0
            self._redraw_cell(idx)

    def _redraw_cell(self, idx):
        color = self.C_CELL_ON if self.cells[idx] == 1 else self.C_CELL_OFF
        self.canvas.itemconfig(self.rects[idx], fill=color)

    def _set_cells(self, cells):
        self.cells = list(cells)
        for i, v in enumerate(self.cells):
            self.canvas.itemconfig(
                self.rects[i],
                fill=self.C_CELL_ON if v == 1 else self.C_CELL_OFF)

    def _save_pattern(self):
        if sum(self.cells) == 0:
            messagebox.showwarning("Prázdná mřížka",
                                   "Nakresli nejdříve vzor, pak ho ulož.")
            return
        max_rec = GRID * GRID // 10   # ~10 vzorů pro 10×10
        if len(self.saved_patterns) >= max_rec:
            messagebox.showwarning("Limit",
                f"Doporučený max. počet vzorů je {max_rec}.")
            return
        vec = grid_to_vec(self.cells)
        self.saved_patterns.append(vec)
        self.net.train(self.saved_patterns)
        n = len(self.saved_patterns)
        self.status_var.set(f"Vzor {n} uložen  |  celkem uloženo: {n}")

    def _repair_sync(self):
        if not self.saved_patterns:
            messagebox.showwarning("Žádný vzor", "Nejdříve ulož alespoň jeden vzor.")
            return
        vec = grid_to_vec(self.cells)
        result = self.net.recover_sync(vec)
        self._set_cells(vec_to_cells(result))
        self.status_var.set("Synchronní obnova dokončena.")

    def _repair_async(self):
        if not self.saved_patterns:
            messagebox.showwarning("Žádný vzor", "Nejdříve ulož alespoň jeden vzor.")
            return
        vec = grid_to_vec(self.cells)
        result = self.net.recover_async(vec)
        self._set_cells(vec_to_cells(result))
        self.status_var.set("Asynchronní obnova dokončena.")

    def _add_noise(self):
        noisy = self.cells[:]
        n_flip = max(1, int(GRID * GRID * 0.20))
        for idx in random.sample(range(GRID * GRID), n_flip):
            noisy[idx] = 1 - noisy[idx]
        self._set_cells(noisy)
        self.status_var.set(f"Přidán šum – překlopeno {n_flip} buněk.")

    def _clear_grid(self):
        self._set_cells([0] * (GRID * GRID))
        self.status_var.set("Mřížka vymazána.")

    def _show_patterns(self):
        if not self.saved_patterns:
            messagebox.showinfo("Uložené vzory", "Žádné vzory nejsou uloženy.")
            return

        win = tk.Toplevel(self.root)
        win.title("Uložené vzory")
        win.configure(bg=self.C_BG)
        win.resizable(False, False)

        tk.Label(win, text=f"Uloženo vzorů: {len(self.saved_patterns)}",
                 bg=self.C_BG, fg=self.C_ACCENT,
                 font=("Segoe UI", 12, "bold")).pack(pady=10)

        frame = tk.Frame(win, bg=self.C_BG)
        frame.pack(padx=12, pady=(0, 12))

        MINI = 14
        P    = 2
        for idx, vec in enumerate(self.saved_patterns):
            col_frame = tk.Frame(frame, bg=self.C_PANEL,
                                 highlightbackground=self.C_GRID, highlightthickness=1)
            col_frame.grid(row=0, column=idx, padx=6)

            tk.Label(col_frame, text=f"Vzor {idx+1}",
                     bg=self.C_PANEL, fg=self.C_TEXT,
                     font=("Segoe UI", 8)).pack(pady=(4, 2))

            cells = vec_to_cells(vec)
            c = tk.Canvas(col_frame,
                          width=GRID*(MINI+P)+P,
                          height=GRID*(MINI+P)+P,
                          bg=self.C_PANEL, highlightthickness=0)
            c.pack(padx=4, pady=(0, 6))
            for r in range(GRID):
                for col in range(GRID):
                    x0 = P + col*(MINI+P)
                    y0 = P + r*(MINI+P)
                    fill = self.C_CELL_ON if cells[r*GRID+col] else self.C_CELL_OFF
                    c.create_rectangle(x0, y0, x0+MINI, y0+MINI,
                                       fill=fill, outline=self.C_GRID, width=1)

        def load_to_grid(i):
            self._set_cells(vec_to_cells(self.saved_patterns[i]))
            self.status_var.set(f"Vzor {i+1} načten do mřížky.")
            win.destroy()

        btn_frame = tk.Frame(win, bg=self.C_BG)
        btn_frame.pack(pady=(0, 10))
        for i in range(len(self.saved_patterns)):
            tk.Button(btn_frame, text=f"Načíst vzor {i+1}",
                      command=lambda i=i: load_to_grid(i),
                      bg=self.C_PANEL, fg=self.C_ACCENT,
                      font=("Segoe UI", 9), bd=0, padx=8, pady=4,
                      cursor="hand2").grid(row=0, column=i, padx=4)