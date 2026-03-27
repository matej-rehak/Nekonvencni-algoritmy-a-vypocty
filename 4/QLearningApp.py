import tkinter as tk
from tkinter import ttk, messagebox
import random

from GameEnviroment import DEFAULT_START, DEFAULT_CHEESE, DEFAULT_HOLES, GRID_SIZE


class QLearningAgent:

    def __init__(self, start=DEFAULT_START, cheese=DEFAULT_CHEESE, holes=None):
        self.start = start
        self.cheese = cheese
        self.holes = holes if holes is not None else set(DEFAULT_HOLES)
        self.reset_agent()

    def reset_agent(self):
        self.q_table = [[0.0] * 4 for _ in range(GRID_SIZE * GRID_SIZE)]
        self.alpha = 0.1
        self.gamma = 0.9
        self.epsilon = 1.0
        self.eps_min = 0.01
        self.eps_decay = 0.995

    def update_map(self, start, cheese, holes):
        self.start = start
        self.cheese = cheese
        self.holes = holes

    def state_to_idx(self, pos):
        return pos[0] * GRID_SIZE + pos[1]

    def choose_action(self, state_idx):
        if random.random() < self.epsilon:
            return random.randint(0, 3)
        q_values = self.q_table[state_idx]
        max_q = max(q_values)
        best_actions = [i for i, q in enumerate(q_values) if q == max_q]
        return random.choice(best_actions)

    def update(self, s, a, r, s_next, done):
        if done:
            target = r
        else:
            target = r + self.gamma * max(self.q_table[s_next])
        self.q_table[s][a] += self.alpha * (target - self.q_table[s][a])

    def decay_epsilon(self):
        self.epsilon = max(self.eps_min, self.epsilon * self.eps_decay)

    def get_best_path(self):
        path = [self.start]
        state = self.start
        visited = {state}

        for _ in range(50):
            idx = self.state_to_idx(state)
            q_values = self.q_table[idx]
            max_q = max(q_values)
            best_actions = [i for i, q in enumerate(q_values) if q == max_q]
            action = random.choice(best_actions)

            dr, dc = ACTIONS[action]
            r, c = state
            nr = max(0, min(GRID_SIZE - 1, r + dr))
            nc = max(0, min(GRID_SIZE - 1, c + dc))
            state = (nr, nc)

            path.append(state)

            if state == self.cheese or state in self.holes:
                break
            if state in visited:
                break
            visited.add(state)

        return path
