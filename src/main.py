import sys
import os


def _find_base():
    if getattr(sys, 'frozen', False):
        return sys._MEIPASS
    d = os.path.dirname(os.path.abspath(__file__))
    if os.path.isfile(os.path.join(d, 'splash.py')):
        return d
    alt = os.path.join(d, 'src', 'splash.py')
    if os.path.isfile(alt):
        return os.path.join(d, 'src')
    return d


BASE = _find_base()
os.chdir(BASE)

if getattr(sys, 'frozen', False):
    import customtkinter as ctk
    from splash import SplashScreen
    from setup_wizard import SetupWizard, is_setup_complete
    from gui import MainApp
else:
    import importlib.util
    def _load(name):
        p = os.path.join(BASE, name + '.py')
        spec = importlib.util.spec_from_file_location(name, p)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[name] = mod
        spec.loader.exec_module(mod)
        return mod
    _splash = _load('splash')
    _setup = _load('setup_wizard')
    _gui = _load('gui')
    import customtkinter as ctk
    SplashScreen = _splash.SplashScreen
    SetupWizard = _setup.SetupWizard
    is_setup_complete = _setup.is_setup_complete
    MainApp = _gui.MainApp


def main():
    root = ctk.CTk()
    root.withdraw()
    splash = SplashScreen(root)

    if not is_setup_complete():
        splash.set_status("First-time setup required...")
        splash.after(1200, lambda: _run_setup(root, splash))
    else:
        splash.set_status("Ready!")
        splash.after(1500, lambda: _launch_app(root, splash))

    root.mainloop()


def _run_setup(root, splash):
    splash.close()

    def on_setup_done():
        _launch_app(root, None)

    SetupWizard(root, on_complete=on_setup_done)


def _launch_app(root, splash):
    if splash:
        splash.close()
    root.deiconify()
    root.geometry("820x680")
    root.minsize(700, 560)
    root.title("PyDLP - YouTube Downloader")
    MainApp(root)


if __name__ == "__main__":
    main()
