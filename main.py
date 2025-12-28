import tkinter as tk
from gui import DFSGUI

if __name__ == "__main__":
    root = tk.Tk()
    root.configure(bg="white")  # Set background color for the main window
    app = DFSGUI(root)
    root.mainloop() 