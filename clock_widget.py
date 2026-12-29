
import tkinter as tk
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageTk, ImageChops


class ClockWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)

        self.overrideredirect(True)

        self.key = "#010203"
        self.configure(bg=self.key)

        try:
            self.wm_attributes("-transparentcolor", self.key)
        except tk.TclError:
            pass

        self.width = self.winfo_screenwidth()
        self.height = 270

        self.geometry(
            f"{self.width}x{self.height}+0+0"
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

        self.image_label = self.canvas.create_image(
            0, 0, anchor="nw"
        )

        self.update_clock()

    def get_font(self, size, light=True):
        if light:
            path = "C:/Windows/Fonts/segoeuil.ttf"
        else:
            path = "C:/Windows/Fonts/segoeui.ttf"

        try:
            return ImageFont.truetype(path, size)
        except OSError:
            return ImageFont.truetype("arial.ttf", size)

    def create_glass_text(self, draw, mask, text, font, y):
        bbox = draw.textbbox(
            (0, 0), text, font=font
        )

        text_width = bbox[2] - bbox[0]
        x = (self.width - text_width) // 2 - bbox[0]

        draw.text(
            (x + 2, y + 5),
            text,
            font=font,
            fill=255
        )

        return x

    def render_clock(self):
        W = self.width
        H = self.height

        img = Image.new("RGB", (W, H), self.key)

        # Sana
        date_font = self.get_font(17, False)

        date = datetime.now().strftime(
            "%A, %B %d"
        )

        date_draw = ImageDraw.Draw(img)

        bbox = date_draw.textbbox(
            (0, 0), date, font=date_font
        )

        date_x = (W - (bbox[2] - bbox[0])) // 2

        date_draw.text(
            (date_x, 9),
            date,
            font=date_font,
            fill="#AAB9D2"
        )

        # Soat maskasi
        time = datetime.now().strftime("%H:%M")

        font_size = min(245, int(W * 0.35))
        font = self.get_font(font_size)

        mask = Image.new("L", (W, H), 0)
        md = ImageDraw.Draw(mask)

        bbox = md.textbbox((0, 0), time, font=font)
        text_height = bbox[3] - bbox[1]
        y = 20 + (190 - text_height) // 2 - bbox[1]

        x = (W - (bbox[2] - bbox[0])) // 2 - bbox[0]

        md.text(
            (x, y),
            time,
            font=font,
            fill=255
        )

        # Yumshoq soya
        shadow = Image.new("L", (W, H), 0)
        shadow.paste(mask, (0, 4))

        shadow = shadow.filter(
            ImageFilter.GaussianBlur(7)
        )

        shadow_color = Image.new(
            "RGB", (W, H), "#344666"
        )

        img.paste(
            shadow_color,
            (0, 0),
            shadow.point(lambda p: int(p * 0.65))
        )

        # Shisha gradienti
        gradient = Image.new("RGB", (W, H))
        gd = ImageDraw.Draw(gradient)

        top = (239, 247, 255)
        bottom = (105, 129, 174)

        for row in range(H):
            t = row / H

            color = tuple(
                int(top[i] * (1 - t) + bottom[i] * t)
                for i in range(3)
            )

            gd.line(
                (0, row, W, row),
                fill=color
            )

        img.paste(gradient, (0, 0), mask)

        # Yuqoridagi shisha yorug'ligi
        highlight = Image.new("L", (W, H), 0)
        hd = ImageDraw.Draw(highlight)

        hd.text(
            (x, y),
            time,
            font=font,
            fill=255
        )

        fade = Image.new("L", (W, H), 0)
        fd = ImageDraw.Draw(fade)

        for row in range(H):
            alpha = max(0, 100 - row * 2)
            fd.line((0, row, W, row), fill=alpha)

        highlight = ImageChops.multiply(
            highlight, fade
        )

        white = Image.new("RGB", (W, H), "#FFFFFF")

        img.paste(
            white,
            (0, 0),
            highlight
        )

        return ImageTk.PhotoImage(img)

    def update_clock(self):
        self.photo = self.render_clock()

        self.canvas.itemconfigure(
            self.image_label,
            image=self.photo
        )

        self.after(1000, self.update_clock)

