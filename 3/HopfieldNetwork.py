import numpy as np
import random

class HopfieldNetwork:
    def __init__(self, size):
        self.size = size
        self.W = np.zeros((size, size))
        self.n_patterns = 0

    def train(self, patterns):
        self.W = np.zeros((self.size, self.size))
        for p in patterns:
            self.W += np.outer(p, p)
        np.fill_diagonal(self.W, 0)
        self.n_patterns = len(patterns)

    def recover_sync(self, state, max_iter=20):
        state = state.copy()
        for _ in range(max_iter):
            new_state = np.sign(self.W @ state) #maticový součin každý neuron dostane čísloaždý neuron dostane číslo
            new_state[new_state == 0] = 1
            if np.array_equal(new_state, state):
                break
            state = new_state
        return state

    def recover_async(self, state, max_iter=100):
        state = state.copy()
        stable = 0
        for _ in range(max_iter):
            order = list(range(self.size))
            random.shuffle(order)
            changed = False
            for i in order:
                val = 1 if np.dot(self.W[i], state) >= 0 else -1
                if val != state[i]:
                    state[i] = val
                    changed = True
            stable = 0 if changed else stable + 1
            if stable >= 2:
                break
        return state