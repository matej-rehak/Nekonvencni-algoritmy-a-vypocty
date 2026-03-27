import tkinter as tk
from tkinter import ttk, messagebox
import random

from App import App

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Find the Cheese - Q-learning")
    root.geometry("850x650")
    root.resizable(False, False)
    root.configure(bg="#2B2B2B")
    app = App(root)
    root.mainloop()
