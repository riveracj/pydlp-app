import os
import sys
import threading
from yt_dlp import YoutubeDL


def get_appdata_dir():
    base = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
    path = os.path.join(base, "PyDLP")
    os.makedirs(path, exist_ok=True)
    return path


def get_bin_dir():
    path = os.path.join(get_appdata_dir(), "bin")
    os.makedirs(path, exist_ok=True)
    return path


class Downloader:
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        self._cancel_flag = threading.Event()

    def cancel(self):
        self._cancel_flag.set()

    def resolve_format(self, label):
        label = label.lower().strip()
        if label == "best video":
            return None
        if label.startswith("4k") or label == "2160p":
            return "bestvideo[height<=2160]+bestaudio/best[height<=2160]"
        if label.startswith("1440") or label == "1440p":
            return "bestvideo[height<=1440]+bestaudio/best[height<=1440]"
        if label.startswith("1080") or label == "1080p":
            return "bestvideo[height<=1080]+bestaudio/best[height<=1080]"
        if label.startswith("720") or label == "720p":
            return "bestvideo[height<=720]+bestaudio/best[height<=720]"
        if label.startswith("480") or label == "480p":
            return "bestvideo[height<=480]+bestaudio/best[height<=480]"
        if label.startswith("360") or label == "360p":
            return "bestvideo[height<=360]+bestaudio/best[height<=360]"
        if label == "audio only":
            return "bestaudio/best"
        return None

    def progress_hook(self, d):
        if self._cancel_flag.is_set():
            raise KeyboardInterrupt("Download cancelled by user")

        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            speed = d.get("speed", 0)
            eta = d.get("eta", 0)
            pct = (downloaded / total * 100) if total > 0 else 0
            filename = os.path.basename(d.get("filename", ""))
            if self.progress_callback:
                self.progress_callback(pct, speed, eta, filename, "downloading")
        elif d["status"] == "finished":
            filename = os.path.basename(d.get("filename", ""))
            if self.progress_callback:
                self.progress_callback(100, 0, 0, filename, "finished")
        elif d["status"] == "error":
            if self.progress_callback:
                self.progress_callback(0, 0, 0, "", "error")

    def download(self, url, save_path, format_label, cookies_path):
        self._cancel_flag.clear()
        bin_dir = get_bin_dir()
        deno_exe = os.path.join(bin_dir, "deno.exe")
        ffmpeg_exe = os.path.join(bin_dir, "ffmpeg.exe")

        env = os.environ.copy()
        if os.path.isfile(deno_exe):
            env["PATH"] = bin_dir + os.pathsep + env["PATH"]
        if os.path.isfile(ffmpeg_exe):
            env["PATH"] = bin_dir + os.pathsep + env["PATH"]

        fmt = self.resolve_format(format_label)
        outtmpl = os.path.join(save_path, "%(title)s.%(ext)s")

        ydl_opts = {
            "outtmpl": outtmpl,
            "progress_hooks": [self.progress_hook],
            "quiet": True,
            "no_warnings": True,
            "extract_flat": False,
        }

        if os.path.isfile(cookies_path):
            ydl_opts["cookiefile"] = cookies_path

        if fmt:
            ydl_opts["format"] = fmt

        def run():
            try:
                with YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                if self.progress_callback:
                    self.progress_callback(100, 0, 0, "", "complete")
            except KeyboardInterrupt:
                if self.progress_callback:
                    self.progress_callback(0, 0, 0, "", "cancelled")
            except Exception as e:
                if self.progress_callback:
                    self.progress_callback(0, 0, 0, str(e), "error")

        thread = threading.Thread(target=run, daemon=True)
        thread.start()
        return thread
