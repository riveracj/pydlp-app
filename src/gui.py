import os
import json
import re
import customtkinter as ctk
from tkinter import filedialog, messagebox

from downloader import Downloader, get_appdata_dir


SETTINGS_PATH = os.path.join(get_appdata_dir(), "settings.json")


def load_settings():
    default = {"save_path": ""}
    if os.path.isfile(SETTINGS_PATH):
        try:
            with open(SETTINGS_PATH, "r") as f:
                return {**default, **json.load(f)}
        except:
            pass
    return default


def save_settings(data):
    os.makedirs(os.path.dirname(SETTINGS_PATH), exist_ok=True)
    with open(SETTINGS_PATH, "w") as f:
        json.dump(data, f)


class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.configure(fg_color="#16162a")

        settings = load_settings()
        default_save = settings.get("save_path", "") or os.path.join(
            os.path.expanduser("~"), "Videos", "PyDLP")
        self.save_path = ctk.StringVar(value=default_save)

        self.downloader = Downloader(progress_callback=self._on_progress)
        self.is_downloading = False
        self.current_filename = ""

        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_ui(self):
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self.root, fg_color="#1e1e32", corner_radius=0,
                              height=60)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_propagate(False)

        inner = ctk.CTkFrame(header, fg_color="transparent")
        inner.grid(row=0, column=0, padx=25, pady=12, sticky="w")
        inner.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(inner, text="PyDLP", font=ctk.CTkFont(size=20, weight="bold"),
                     text_color="#00d2ff").grid(row=0, column=0, padx=(0, 8))
        ctk.CTkLabel(inner, text="YouTube Downloader",
                     font=ctk.CTkFont(size=12),
                     text_color="#606080").grid(row=0, column=1)

        main = ctk.CTkFrame(self.root, fg_color="transparent")
        main.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)

        self._build_card(main)

        self.status_bar = ctk.CTkLabel(self.root, text="Ready",
                                       font=ctk.CTkFont(size=11),
                                       text_color="#505060", anchor="w")
        self.status_bar.grid(row=2, column=0, sticky="ew", padx=25, pady=(0, 8))

    def _build_card(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(0, weight=1)

        scroll = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll.grid(row=0, column=0, sticky="nsew", padx=20, pady=(15, 5))
        scroll.grid_columnconfigure(0, weight=1)

        card = ctk.CTkFrame(scroll, fg_color="#1e1e32", corner_radius=14)
        card.grid(row=0, column=0, sticky="nsew", pady=(0, 15))
        card.grid_columnconfigure(0, weight=1)

        r = 0

        section = ctk.CTkFrame(card, fg_color="transparent")
        section.grid(row=r, column=0, sticky="ew", padx=25, pady=(20, 5))
        section.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(section, text="Video URL",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#c0c0d0").grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.url_entry = ctk.CTkEntry(section,
                                      placeholder_text="Paste YouTube URL here...",
                                      height=38,
                                      font=ctk.CTkFont(size=13))
        self.url_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))

        paste_btn = ctk.CTkButton(section, text="Paste", width=70, height=38,
                                  command=self._paste_url,
                                  fg_color="#2a2a45", text_color="#c0c0d0",
                                  hover_color="#3a3a55",
                                  font=ctk.CTkFont(size=12))
        paste_btn.grid(row=0, column=2)
        r += 1

        line = ctk.CTkFrame(card, height=1, fg_color="#2a2a45")
        line.grid(row=r, column=0, sticky="ew", padx=25, pady=(12, 5))
        r += 1

        sec2 = ctk.CTkFrame(card, fg_color="transparent")
        sec2.grid(row=r, column=0, sticky="ew", padx=25, pady=(8, 5))
        sec2.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(sec2, text="Format",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#c0c0d0").grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.format_var = ctk.StringVar(value="Best Video")
        self.format_menu = ctk.CTkOptionMenu(
            sec2, variable=self.format_var,
            values=["Best Video", "4K / 2160p", "1440p", "1080p",
                    "720p", "480p", "360p", "Audio Only"],
            fg_color="#2a2a45", button_color="#3a3a55",
            button_hover_color="#4a4a65",
            dropdown_fg_color="#2a2a45",
            dropdown_hover_color="#3a3a55",
            text_color="#c0c0d0",
            font=ctk.CTkFont(size=12), width=180)
        self.format_menu.grid(row=0, column=1, sticky="w")
        r += 1

        sec3 = ctk.CTkFrame(card, fg_color="transparent")
        sec3.grid(row=r, column=0, sticky="ew", padx=25, pady=(8, 5))
        sec3.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(sec3, text="Save to",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#c0c0d0").grid(row=0, column=0, sticky="w", padx=(0, 10))

        self.save_entry = ctk.CTkEntry(sec3, textvariable=self.save_path,
                                       font=ctk.CTkFont(size=12), height=38)
        self.save_entry.grid(row=0, column=1, sticky="ew", padx=(0, 8))

        browse_btn = ctk.CTkButton(sec3, text="Browse", width=70, height=38,
                                   command=self._browse_save,
                                   fg_color="#2a2a45", text_color="#c0c0d0",
                                   hover_color="#3a3a55",
                                   font=ctk.CTkFont(size=12))
        browse_btn.grid(row=0, column=2)
        r += 1

        line2 = ctk.CTkFrame(card, height=1, fg_color="#2a2a45")
        line2.grid(row=r, column=0, sticky="ew", padx=25, pady=(12, 5))
        r += 1

        self.dl_btn = ctk.CTkButton(card, text="Download", height=44,
                                    font=ctk.CTkFont(size=14, weight="bold"),
                                    command=self._toggle_download,
                                    fg_color="#00d2ff", text_color="#000000",
                                    hover_color="#00b8e6",
                                    corner_radius=10)
        self.dl_btn.grid(row=r, column=0, sticky="ew", padx=25, pady=(8, 5))
        r += 1

        progress_card = ctk.CTkFrame(card, fg_color="#252540", corner_radius=10)
        progress_card.grid(row=r, column=0, sticky="ew", padx=25, pady=(5, 10))
        progress_card.grid_columnconfigure(0, weight=1)

        self.progress_bar = ctk.CTkProgressBar(progress_card, height=8,
                                               corner_radius=4,
                                               fg_color="#3a3a55",
                                               progress_color="#00d2ff")
        self.progress_bar.grid(row=0, column=0, sticky="ew", padx=15, pady=(12, 5))
        self.progress_bar.set(0)

        info = ctk.CTkFrame(progress_card, fg_color="transparent")
        info.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 8))
        info.grid_columnconfigure(0, weight=1)

        self.file_label = ctk.CTkLabel(info, text="", font=ctk.CTkFont(size=11),
                                       text_color="#a0a0b0")
        self.file_label.grid(row=0, column=0, sticky="w")

        self.speed_label = ctk.CTkLabel(info, text="", font=ctk.CTkFont(size=11),
                                        text_color="#808090")
        self.speed_label.grid(row=0, column=1, sticky="e", padx=(10, 5))

        self.eta_label = ctk.CTkLabel(info, text="", font=ctk.CTkFont(size=11),
                                      text_color="#808090")
        self.eta_label.grid(row=0, column=2, sticky="e")
        r += 1

        queue_card = ctk.CTkFrame(card, fg_color="#252540", corner_radius=10)
        queue_card.grid(row=r, column=0, sticky="ew", padx=25, pady=(0, 20))
        queue_card.grid_columnconfigure(0, weight=1)

        queue_header = ctk.CTkFrame(queue_card, fg_color="transparent")
        queue_header.grid(row=0, column=0, sticky="ew", padx=15, pady=(8, 3))

        ctk.CTkLabel(queue_header, text="History",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#808090").grid(row=0, column=0, sticky="w")

        clear_btn = ctk.CTkButton(queue_header, text="Clear", width=50, height=22,
                                  command=self._clear_queue,
                                  fg_color="#2a2a45", text_color="#808090",
                                  hover_color="#3a3a55",
                                  font=ctk.CTkFont(size=10))
        clear_btn.grid(row=0, column=1, sticky="e")

        self.queue_text = ctk.CTkTextbox(queue_card, height=90,
                                         font=ctk.CTkFont(size=11),
                                         fg_color="#1e1e32",
                                         text_color="#808090",
                                         state="disabled")
        self.queue_text.grid(row=1, column=0, sticky="ew", padx=15, pady=(0, 10))

    def _paste_url(self):
        try:
            clip = self.root.clipboard_get()
            if clip.startswith("http"):
                self.url_entry.delete(0, "end")
                self.url_entry.insert(0, clip)
        except:
            pass

    def _browse_save(self):
        path = filedialog.askdirectory(title="Select save folder",
                                       initialdir=self.save_path.get())
        if path:
            self.save_path.set(path)
            save_settings({"save_path": path})

    def _toggle_download(self):
        if self.is_downloading:
            self.downloader.cancel()
            return

        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("No URL", "Please paste a YouTube URL first")
            return

        if not re.match(r'^https?://(www\.)?youtube\.com/watch\?v=', url) and \
           not re.match(r'^https?://youtu\.be/', url) and \
           not re.match(r'^https?://(www\.)?youtube\.com/shorts/', url):
            result = messagebox.askyesno("Unrecognized URL",
                                         "This doesn't look like a YouTube URL. Download anyway?")
            if not result:
                return

        save = self.save_path.get().strip()
        if not save:
            save = os.path.join(os.path.expanduser("~"), "Videos", "PyDLP")
            self.save_path.set(save)
        os.makedirs(save, exist_ok=True)

        fmt = self.format_var.get()
        cookies = os.path.join(get_appdata_dir(), "cookies.txt")
        if not os.path.isfile(cookies):
            messagebox.showwarning("No cookies",
                                   "cookies.txt not found. Please run setup first.")
            return

        self.is_downloading = True
        self.dl_btn.configure(text="Cancel", fg_color="#ff4444", hover_color="#cc3333",
                              text_color="#ffffff")
        self.progress_bar.set(0)
        self.file_label.configure(text="Starting...")
        self.speed_label.configure(text="")
        self.eta_label.configure(text="")
        self.status_bar.configure(text="Starting download...")

        self.downloader.download(url, save, fmt, cookies)

    def _on_progress(self, pct, speed, eta, filename, status):
        def upd():
            if status == "downloading":
                self.progress_bar.set(pct / 100)
                speed_str = f"{speed / 1024 / 1024:.1f} MB/s" if speed else ""
                eta_str = f"{int(eta)}s" if eta else ""
                self.file_label.configure(text=filename)
                self.speed_label.configure(text=speed_str)
                self.eta_label.configure(text=eta_str)
                self.status_bar.configure(text=f"Downloading... {pct:.0f}%")
            elif status == "finished":
                self.file_label.configure(text=f"✓ {filename}")
            elif status == "complete":
                self.progress_bar.set(1)
                self.file_label.configure(text="Download complete!")
                self.speed_label.configure(text="")
                self.eta_label.configure(text="")
                self.status_bar.configure(text="Ready")
                self._reset_button()
                self._add_to_queue(self.current_filename or "Complete")
            elif status == "error":
                self.progress_bar.set(0)
                self.file_label.configure(text="")
                self.status_bar.configure(text="Error")
                self._reset_button()
                msg = filename or "Unknown download error"
                messagebox.showerror("Download Error", msg)
            elif status == "cancelled":
                self.progress_bar.set(0)
                self.file_label.configure(text="Cancelled")
                self.status_bar.configure(text="Cancelled")
                self._reset_button()
        self.root.after(0, upd)

    def _reset_button(self):
        self.is_downloading = False
        self.dl_btn.configure(text="Download",
                              fg_color="#00d2ff", hover_color="#00b8e6",
                              text_color="#000000")

    def _add_to_queue(self, text):
        self.queue_text.configure(state="normal")
        self.queue_text.insert("end", f"✓ {text}\n")
        self.queue_text.see("end")
        self.queue_text.configure(state="disabled")

    def _clear_queue(self):
        self.queue_text.configure(state="normal")
        self.queue_text.delete("0.0", "end")
        self.queue_text.configure(state="disabled")

    def _on_close(self):
        if self.is_downloading:
            self.downloader.cancel()
        save_settings({"save_path": self.save_path.get()})
        self.root.destroy()
