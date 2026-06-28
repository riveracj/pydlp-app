import customtkinter as ctk


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)

        w, h = 440, 280
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x = (sw - w) // 2
        y = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

        self.attributes("-topmost", True)
        self.configure(fg_color="#1a1a2e")

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.grid(row=0, column=0, sticky="nsew")
        main.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(main, text="PyDLP", font=ctk.CTkFont(size=42, weight="bold"),
                     text_color="#00d2ff").grid(row=0, column=0, pady=(50, 0))

        ctk.CTkLabel(main, text="YouTube Downloader",
                     font=ctk.CTkFont(size=15),
                     text_color="#808090").grid(row=1, column=0, pady=(0, 30))

        self.progress = ctk.CTkProgressBar(main, width=300, height=6,
                                           corner_radius=3,
                                           fg_color="#2a2a3e",
                                           progress_color="#00d2ff")
        self.progress.grid(row=2, column=0, pady=(0, 12))
        self.progress.set(0)

        self.status_label = ctk.CTkLabel(main, text="Starting...",
                                         font=ctk.CTkFont(size=11),
                                         text_color="#606070")
        self.status_label.grid(row=3, column=0)

        self.update()

    def set_progress(self, pct):
        self.progress.set(pct / 100)
        self.update()

    def set_status(self, text):
        self.status_label.configure(text=text)
        self.update()

    def close(self):
        self.grab_release()
        self.destroy()
