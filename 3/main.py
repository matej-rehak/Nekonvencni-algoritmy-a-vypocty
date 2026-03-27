import tkinter as tk
from tkinter import messagebox
import numpy as np
import random
from HopfieldApp import HopfieldApp

if __name__ == "__main__":
    root = tk.Tk()
    app = HopfieldApp(root)
    root.mainloop()