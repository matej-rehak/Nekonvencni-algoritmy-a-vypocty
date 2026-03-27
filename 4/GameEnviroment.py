import tkinter as tk
from tkinter import ttk, messagebox
import random

# === Konstanty modulu ===

GRID_SIZE = 10
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # nahoru, dolu, vlevo, vpravo
ACTION_NAMES = ["\u2191", "\u2193", "\u2190", "\u2192"]
R_CHEESE = +100
R_HOLE = -100
R_STEP = -1
CELL_SIZE = 40

# Vychozi pozice
DEFAULT_START = (0, 0)
DEFAULT_CHEESE = (3, 3)
DEFAULT_HOLES = {(1, 1), (1, 4), (2, 4), (3, 4), (0, 3)}

class GameEnvironment:

    def __init__(self, start=DEFAULT_START, cheese=DEFAULT_CHEESE, holes=None):
        self.start = start
        self.cheese = cheese
        self.holes = holes if holes is not None else set(DEFAULT_HOLES)
        self.state = self.start

    def reset(self):
        self.state = self.start
        return self.state

    def step(self, action):
        dr, dc = ACTIONS[action]
        r, c = self.state
        nr, nc = r + dr, c + dc

        nr = max(0, min(GRID_SIZE - 1, nr))
        nc = max(0, min(GRID_SIZE - 1, nc))

        self.state = (nr, nc)

        if self.state == self.cheese:
            return self.state, R_CHEESE, True
        if self.state in self.holes:
            return self.state, R_HOLE, True

        return self.state, R_STEP, False
