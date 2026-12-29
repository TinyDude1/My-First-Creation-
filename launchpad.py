import customtkinter as ctk
import os
import subprocess
import json


class Launchpad(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)

        self.title("Launchpad")
        self.geometry("850x600")
        self.configure(fg_color="#17181D")

        self.apps = self.get_apps()

        title = ctk.CTkLabel(
            self,
            text="Launchpad",
            font=("Segoe UI", 32, "bold")
        )
        title.pack(pady=20)

        self.search = ctk.CTkEntry(
            self,
            placeholder_text="Search applications...",
            width=400,
            height=40
        )
        self.search.pack(pady=15)
        self.search.bind("<KeyRelease>", self.filter_apps)

        self.app_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )
        self.app_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=20
        )

        self.show_apps(self.apps)

    def get_apps(self):
        try:
            command = [
                "powershell",
                "-NoProfile",
                "-Command",
                "Get-StartApps | Select-Object Name,AppID | ConvertTo-Json -Compress"
            ]

            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=20
            )

            data = json.loads(result.stdout)

            if isinstance(data, dict):
                data = [data]

            return data

        except Exception as error:
            print(error)
            return []

    def show_apps(self, apps):
        for widget in self.app_frame.winfo_children():
            widget.destroy()

        for index, app in enumerate(apps):
            name = app.get("Name", "Unknown")
            app_id = app.get("AppID", "")

            button = ctk.CTkButton(
                self.app_frame,
                text=f"📱\n{name}",
                width=145,
                height=95,
                corner_radius=18,
                fg_color="#292B33",
                hover_color="#414550",
                font=("Segoe UI", 14),
                command=lambda aid=app_id: self.open_app(aid)
            )

            button.grid(
                row=index // 4,
                column=index % 4,
                padx=12,
                pady=12
            )

    def filter_apps(self, event=None):
        query = self.search.get().lower()

        filtered = [
            app for app in self.apps
            if query in app.get("Name", "").lower()
        ]

        self.show_apps(filtered)

    def open_app(self, app_id):
        if app_id:
            try:
                os.startfile("shell:AppsFolder\\" + app_id)
            except Exception as error:
                print(error)