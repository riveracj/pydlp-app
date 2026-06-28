import os
import shutil
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox

from downloader import get_appdata_dir, get_bin_dir


SETUP_FLAG = os.path.join(get_appdata_dir(), "setup_complete.flag")
COOKIES_DEST = os.path.join(get_appdata_dir(), "cookies.txt")


def is_setup_complete():
    return os.path.isfile(SETUP_FLAG) and os.path.isfile(COOKIES_DEST)


class SetupWizard(ctk.CTkToplevel):
    def __init__(self, parent, on_complete=None):
        super().__init__(parent)
        self.on_complete = on_complete
        self.title("PyDLP - Setup")
        self.geometry("560x520")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        self.configure(fg_color="#1e1e2e")

        self.cookies_loaded = os.path.isfile(COOKIES_DEST)
        self.downloading = False

        self._build_ui()
        if self.cookies_loaded:
            self._show_step2()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 5))
        header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(header, text="Welcome to PyDLP",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color="#ffffff").grid(row=0, column=0, sticky="w")

        self.step_label = ctk.CTkLabel(header, text="Step 1 of 3: Upload cookies.txt",
                                       font=ctk.CTkFont(size=12),
                                       text_color="#808090")
        self.step_label.grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.content.grid_columnconfigure(0, weight=1)

        self._build_step1()

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def _build_step1(self):
        self._clear_content()
        self.step_label.configure(text="Step 1 of 3: Upload cookies.txt")

        frame = ctk.CTkFrame(self.content, fg_color="#252540", corner_radius=12)
        frame.grid(row=0, column=0, sticky="nsew", pady=10)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(frame, text="Authentication Required",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#ffffff").grid(row=0, column=0, pady=(20, 5), padx=20)

        ctk.CTkLabel(frame, text="Upload your cookies.txt file from Chrome/Edge\nto access private YouTube videos.",
                     font=ctk.CTkFont(size=12),
                     text_color="#a0a0b0", justify="center").grid(row=1, column=0, pady=(0, 15), padx=20)

        browse_btn = ctk.CTkButton(frame, text="Browse cookies.txt",
                                   command=self._browse_cookies,
                                   height=38, width=200,
                                   fg_color="#00d2ff", text_color="#000000",
                                   hover_color="#00b8e6",
                                   font=ctk.CTkFont(size=13, weight="bold"))
        browse_btn.grid(row=2, column=0, pady=(0, 10))

        self.cookie_status = ctk.CTkLabel(frame, text="",
                                          font=ctk.CTkFont(size=12))
        self.cookie_status.grid(row=3, column=0, pady=(0, 10))

        help_frame = ctk.CTkFrame(self.content, fg_color="#1a1a30", corner_radius=10)
        help_frame.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        help_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(help_frame, text="How to export cookies:",
                     font=ctk.CTkFont(size=12, weight="bold"),
                     text_color="#808090").grid(row=0, column=0, sticky="w", padx=15, pady=(10, 5))

        steps = (
            "1. Install 'Get cookies.txt LOCALLY' from Chrome Web Store\n"
            "2. Go to YouTube and log into your account\n"
            "3. Click the extension icon → 'Export'\n"
            "4. Save the file as cookies.txt anywhere on your PC"
        )
        ctk.CTkLabel(help_frame, text=steps, font=ctk.CTkFont(size=11),
                     text_color="#606080", justify="left").grid(
            row=1, column=0, sticky="w", padx=15, pady=(0, 10))

    def _browse_cookies(self):
        path = filedialog.askopenfilename(
            title="Select cookies.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if path:
            try:
                os.makedirs(os.path.dirname(COOKIES_DEST), exist_ok=True)
                shutil.copy2(path, COOKIES_DEST)
                self.cookies_loaded = True
                self.cookie_status.configure(text="✓ cookies.txt loaded successfully",
                                            text_color="#00ff88")
                self.after(500, self._show_step2)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy cookies.txt:\n{e}")

    def _show_step2(self):
        self._clear_content()
        self.step_label.configure(text="Step 2 of 3: Installing Dependencies")

        frame = ctk.CTkFrame(self.content, fg_color="#252540", corner_radius=12)
        frame.grid(row=0, column=0, sticky="nsew", pady=10)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(frame, text="Dependencies",
                     font=ctk.CTkFont(size=15, weight="bold"),
                     text_color="#ffffff").grid(row=0, column=0, pady=(20, 5), padx=20)

        self.dep_status = ctk.CTkLabel(frame, text="",
                                       font=ctk.CTkFont(size=12), justify="left")
        self.dep_status.grid(row=1, column=0, pady=(5, 10), padx=20)

        self.dep_progress = ctk.CTkProgressBar(frame, width=350, height=8,
                                               corner_radius=4,
                                               fg_color="#2a2a3e",
                                               progress_color="#00d2ff")
        self.dep_progress.grid(row=2, column=0, pady=(0, 15))
        self.dep_progress.set(0)

        self.dep_detail = ctk.CTkLabel(frame, text="",
                                       font=ctk.CTkFont(size=11),
                                       text_color="#606080")
        self.dep_detail.grid(row=3, column=0, pady=(0, 20))

        self.after(300, self._start_deps)

    def _start_deps(self):
        threading.Thread(target=self._download_all, daemon=True).start()

    def _download_all(self):
        self._update_status("Checking Deno...", 0)
        bin_dir = get_bin_dir()
        os.makedirs(bin_dir, exist_ok=True)

        deno_path = os.path.join(bin_dir, "deno.exe")
        ffmpeg_path = os.path.join(bin_dir, "ffmpeg.exe")

        if not os.path.isfile(deno_path):
            self._update_status("Downloading Deno...", 10)
            self._download_file(
                "https://github.com/denoland/deno/releases/download/v2.9.0/deno-x86_64-pc-windows-msvc.zip",
                os.path.join(bin_dir, "deno.zip"),
                "Deno", 10, 50
            )
            import zipfile
            with zipfile.ZipFile(os.path.join(bin_dir, "deno.zip"), "r") as zf:
                zf.extract("deno.exe", bin_dir)
            os.remove(os.path.join(bin_dir, "deno.zip"))

        self._update_status("Deno ready ✓", 50)

        if not os.path.isfile(ffmpeg_path):
            self._update_status("Downloading FFmpeg...", 55)
            self._download_file(
                "https://www.gyan.dev/ffmpeg/builds/packages/ffmpeg-release-essentials.zip",
                os.path.join(bin_dir, "ffmpeg.zip"),
                "FFmpeg", 55, 95
            )
            import zipfile
            with zipfile.ZipFile(os.path.join(bin_dir, "ffmpeg.zip"), "r") as zf:
                for member in zf.namelist():
                    if member.endswith("ffmpeg.exe"):
                        zf.extract(member, bin_dir)
                        src = os.path.join(bin_dir, member)
                        if os.path.isfile(src):
                            shutil.move(src, ffmpeg_path)
                        parent = os.path.dirname(os.path.dirname(src))
                        if os.path.isdir(parent):
                            try:
                                shutil.rmtree(parent)
                            except:
                                pass
                        break
            os.remove(os.path.join(bin_dir, "ffmpeg.zip"))

        self._update_status("FFmpeg ready ✓", 95)

        with open(SETUP_FLAG, "w") as f:
            f.write("done")

        self._update_status("Setup complete! ✓", 100)
        self.after(500, self._show_step3)

    def _download_file(self, url, dest, name, start_pct, end_pct):
        import requests
        resp = requests.get(url, stream=True, timeout=30)
        resp.raise_for_status()
        total = int(resp.headers.get("content-length", 0))
        downloaded = 0
        chunk_size = 8192
        with open(dest, "wb") as f:
            for chunk in resp.iter_content(chunk_size=chunk_size):
                if chunk:
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total > 0:
                        pct = start_pct + (end_pct - start_pct) * (downloaded / total)
                        self._update_progress(pct)

    def _update_status(self, text, pct=None):
        def upd():
            self.dep_status.configure(text=text)
            if pct is not None:
                self.dep_progress.set(pct / 100)
        self.after(0, upd)

    def _update_progress(self, pct):
        def upd():
            self.dep_progress.set(pct / 100)
            if pct < 95:
                self.dep_detail.configure(text=f"{pct:.0f}%")
        self.after(0, upd)

    def _show_step3(self):
        self._clear_content()
        self.step_label.configure(text="Step 3 of 3: Ready")

        frame = ctk.CTkFrame(self.content, fg_color="#252540", corner_radius=12)
        frame.grid(row=0, column=0, sticky="nsew", pady=10)
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(frame, text="✓ Setup Complete",
                     font=ctk.CTkFont(size=20, weight="bold"),
                     text_color="#00ff88").grid(row=0, column=0, pady=(30, 10), padx=20)

        ctk.CTkLabel(frame, text="PyDLP is ready to use.\nPaste any YouTube URL and start downloading.",
                     font=ctk.CTkFont(size=13),
                     text_color="#a0a0b0", justify="center").grid(row=1, column=0, pady=(0, 20), padx=20)

        launch_btn = ctk.CTkButton(frame, text="Launch PyDLP",
                                   command=self._finish,
                                   height=42, width=220,
                                   fg_color="#00d2ff", text_color="#000000",
                                   hover_color="#00b8e6",
                                   font=ctk.CTkFont(size=14, weight="bold"))
        launch_btn.grid(row=2, column=0, pady=(0, 30))

    def _finish(self):
        self.grab_release()
        self.destroy()
        if self.on_complete:
            self.after(100, self.on_complete)
