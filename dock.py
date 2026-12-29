
import tkinter as tk
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageTk


class DockWindow(tk.Toplevel):

    def __init__(self, master):
        super().__init__(master)

        self.master = master
        self.overrideredirect(True)

        self.key = "#010203"
        self.configure(bg=self.key)

        try:
            self.wm_attributes("-transparentcolor", self.key)
        except tk.TclError:
            pass

        self.width = 530
        self.height = 105

        self.screen_width = self.winfo_screenwidth()
        self.screen_height = self.winfo_screenheight()

        self.x = (self.screen_width - self.width) // 2
        self.visible_y = self.screen_height - self.height - 15
        self.hidden_y = self.screen_height - 3

        self.is_visible = True
        self.hovered = -1
        self.animation_running = False

        self.geometry(
            f"{self.width}x{self.height}+{self.x}+{self.visible_y}"
        )

        self.canvas = tk.Canvas(
            self,
            width=self.width,
            height=self.height,
            bg=self.key,
            highlightthickness=0,
            bd=0
        )

        self.canvas.pack(fill="both", expand=True)

        self.apps = [
            ("🚀", self.open_launchpad),
            ("📁", lambda: self.open_app("explorer.exe")),
            ("🧮", lambda: self.open_app("calc.exe")),
            ("⚙️", lambda: self.open_app("ms-settings:")),
            ("📝", lambda: self.open_app("notepad.exe"))
        ]

        self.centers = [75, 170, 265, 360, 455]

        self.draw_glass()
        self.draw_icons()

        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Leave>", self.on_leave)
        self.canvas.bind("<Button-1>", self.on_click)

        self.after(500, self.auto_hide_check)

    # LIQUID GLASS

    def draw_glass(self):

        scale = 3
        W = self.width * scale
        H = self.height * scale

        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))

        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)

        md.rounded_rectangle(
            (5, 5, W - 5, H - 5),
            radius=H // 2,
            fill=255
        )

        gradient = Image.new("RGBA", (W, H))
        gd = ImageDraw.Draw(gradient)

        for row in range(H):
            t = row / H

            gd.line(
                (0, row, W, row),
                fill=(
                    240,
                    245,
                    255,
                    int(155 - 45 * t)
                )
            )

        img.paste(gradient, (0, 0), mask)

        border = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bd = ImageDraw.Draw(border)

        bd.rounded_rectangle(
            (5, 5, W - 5, H - 5),
            radius=H // 2,
            outline=(255, 255, 255, 190),
            width=3
        )

        img.alpha_composite(border)

        reflection = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(reflection)

        rd.arc(
            (15, 8, W - 15, H - 8),
            180, 360,
            fill=(255, 255, 255, 140),
            width=5
        )

        img.alpha_composite(reflection)

        img = img.resize(
            (self.width, self.height),
            Image.Resampling.LANCZOS
        )

        background = Image.new(
            "RGB",
            (self.width, self.height),
            self.key
        )

        background.paste(
            img,
            (0, 0),
            img.getchannel("A")
        )

        self.glass_photo = ImageTk.PhotoImage(background)

        self.canvas.create_image(
            0, 0,
            image=self.glass_photo,
            anchor="nw"
        )

    # ICONS

    def draw_icons(self):

        self.canvas.delete("icons")

        for i, (icon, action) in enumerate(self.apps):

            x = self.centers[i]

            if i == self.hovered:

                self.canvas.create_oval(
                    x - 34, 13,
                    x + 34, 81,
                    fill="#747F96",
                    outline="#FFFFFF",
                    width=2,
                    tags="icons"
                )

            size = 41 if i == self.hovered else 35

            self.canvas.create_text(
                x, 47,
                text=icon,
                font=("Segoe UI Emoji", size),
                tags="icons"
            )

    def on_motion(self, event):

        new_hover = -1

        for i, x in enumerate(self.centers):

            if abs(event.x - x) < 38:
                new_hover = i
                break

        if new_hover != self.hovered:

            self.hovered = new_hover
            self.draw_icons()

    def on_leave(self, event):

        self.hovered = -1
        self.draw_icons()

    def on_click(self, event):

        for i, x in enumerate(self.centers):

            if abs(event.x - x) < 38:
                self.apps[i][1]()
                return

    # AUTO HIDE / SHOW

    def auto_hide_check(self):

        if not self.winfo_exists():
            return

        mx, my = self.winfo_pointerxy()

        over_dock = (
            self.x <= mx <= self.x + self.width
            and self.winfo_rooty() <= my <=
            self.winfo_rooty() + self.height
        )

        at_bottom = (
            my >= self.screen_height - 4
            and self.x <= mx <= self.x + self.width
        )

        if at_bottom and not self.is_visible:
            self.show_dock()

        elif self.is_visible and not over_dock:
            if not at_bottom:
                self.hide_dock()

        self.after(120, self.auto_hide_check)

    def show_dock(self):

        self.geometry(
            f"+{self.x}+{self.visible_y}"
        )

        self.is_visible = True

    def hide_dock(self):

        self.geometry(
            f"+{self.x}+{self.hidden_y}"
        )

        self.is_visible = False

    # APPLICATIONS

    def open_app(self, command):

        try:
            subprocess.Popen(command, shell=True)
        except Exception as error:
            print(error)

    def open_launchpad(self):

        from launchpad import Launchpad
        Launchpad(self.master)
