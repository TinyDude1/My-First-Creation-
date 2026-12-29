
import customtkinter as ctk

from dock import DockWindow
from clock_widget import ClockWindow

ctk.set_appearance_mode("dark")

class MacOSTahoe:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.withdraw()

        self.dock = DockWindow(self.root)
        self.clock = ClockWindow(self.root)

        self.root.mainloop()

if __name__ == "__main__":
    MacOSTahoe()

