"""
Uptime Monitoring — desktop launcher with system tray (PyInstaller entry point).

Runs the Flask server in the background and shows a system-tray icon so the app
keeps running even when the browser tab or window is closed. The tray menu lets
the user reopen the dashboard, toggle "start on login", view logs, or quit.

Data (database, keys, logs) is stored next to the executable so it persists.
"""
import os
import sys
import threading
import time
import webbrowser

# ── Paths ──
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)      # next to the .exe
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

LOG_FILE = os.path.join(APP_DIR, "uptime-monitor.log")

# ── Desktop-friendly defaults (user can override in .env) ──
os.environ.setdefault("COOKIE_SECURE", "false")

PORT = int(os.environ.get("PORT", "5000"))
HOST = os.environ.get("HOST", "127.0.0.1")
URL  = f"http://{HOST}:{PORT}/"

APP_NAME = "Uptime Monitoring"


# ── Logging: send stdout/stderr to a file so nothing is lost without a console ──
def _setup_logging():
    try:
        f = open(LOG_FILE, "a", buffering=1, encoding="utf-8")
        sys.stdout = f
        sys.stderr = f
    except Exception:
        pass  # if the folder isn't writable, just carry on


# ── "Start on login": manage a shortcut in the user's Startup folder ──
def _startup_shortcut_path():
    appdata = os.environ.get("APPDATA", "")
    return os.path.join(appdata, "Microsoft", "Windows", "Start Menu",
                        "Programs", "Startup", "UptimeMonitor.lnk")

def is_startup_enabled():
    return os.path.exists(_startup_shortcut_path())

def set_startup(enabled: bool):
    """Create or remove a Startup-folder shortcut to this executable."""
    link = _startup_shortcut_path()
    try:
        if enabled:
            target = sys.executable if getattr(sys, "frozen", False) else sys.executable
            # Use a VBScript one-liner to create the .lnk (no extra deps).
            import subprocess, tempfile
            vbs = (
                'Set s = CreateObject("WScript.Shell")\n'
                f'Set lnk = s.CreateShortcut("{link}")\n'
                f'lnk.TargetPath = "{target}"\n'
                f'lnk.WorkingDirectory = "{APP_DIR}"\n'
                'lnk.Save\n'
            )
            with tempfile.NamedTemporaryFile("w", suffix=".vbs", delete=False) as t:
                t.write(vbs)
                tmp = t.name
            subprocess.run(["cscript", "//nologo", tmp], check=False)
            try: os.remove(tmp)
            except OSError: pass
        else:
            if os.path.exists(link):
                os.remove(link)
        return True
    except Exception as e:
        print(f"[Tray] start-on-login change failed: {e}")
        return False


def _open_dashboard(icon=None, item=None):
    try:
        webbrowser.open(URL)
    except Exception:
        pass

def _open_logs(icon=None, item=None):
    try:
        os.startfile(LOG_FILE)  # noqa: opens in default text editor (Windows)
    except Exception:
        pass


def _make_icon_image():
    """Build the tray icon image. Uses the bundled logo if available, else draws
    a simple teal square with a heartbeat mark."""
    from PIL import Image, ImageDraw
    # Try bundled PNG logo first (sharp), else draw one.
    try:
        import app as _a
        logo_png = os.path.join(_a.BUNDLE_DIR, "logo", "app-logo.png")
        if os.path.exists(logo_png):
            return Image.open(logo_png).convert("RGBA").resize((64, 64))
    except Exception:
        pass
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([2, 2, 61, 61], radius=14, fill=(23, 195, 178, 255))
    d.line([(12, 36), (23, 36), (28, 22), (36, 46), (41, 32), (52, 32)],
           fill=(255, 255, 255, 255), width=4, joint="curve")
    return img


def _run_tray(server_thread):
    import pystray
    from pystray import MenuItem as Item

    def _toggle_startup(icon, item):
        set_startup(not is_startup_enabled())

    def _quit(icon, item):
        icon.stop()
        os._exit(0)   # hard-exit: stops the Flask thread and background loops

    menu = pystray.Menu(
        Item("Open Dashboard", _open_dashboard, default=True),
        Item("Start on login", _toggle_startup, checked=lambda item: is_startup_enabled()),
        Item("Open logs", _open_logs),
        pystray.Menu.SEPARATOR,
        Item("Quit", _quit),
    )
    icon = pystray.Icon(APP_NAME, _make_icon_image(), APP_NAME, menu)
    icon.run()


def main():
    _setup_logging()
    print("=" * 60)
    print(f"  {APP_NAME} — starting (tray mode)")
    print(f"  URL: {URL}")
    print("=" * 60)

    # Import the Flask app (this also runs init_db + background threads).
    import app as application

    # Serve Flask in a background thread so the tray icon owns the main thread.
    def _serve():
        application.app.run(host=HOST, port=PORT, debug=False,
                            threaded=True, use_reloader=False)
    server_thread = threading.Thread(target=_serve, daemon=True)
    server_thread.start()

    # Open the dashboard shortly after startup.
    def _open_soon():
        time.sleep(1.5)
        _open_dashboard()
    threading.Thread(target=_open_soon, daemon=True).start()

    # Tray icon runs on the main thread and keeps the app alive.
    try:
        _run_tray(server_thread)
    except Exception as e:
        # If the tray can't start (rare), fall back to just keeping the server up.
        print(f"[Tray] could not start tray icon: {e}; running headless.")
        while True:
            time.sleep(3600)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(1)
