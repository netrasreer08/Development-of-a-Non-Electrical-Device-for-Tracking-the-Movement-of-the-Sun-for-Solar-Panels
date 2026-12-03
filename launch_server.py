from pathlib import Path
import subprocess, sys, time, urllib.request, webbrowser, tkinter as tk
from tkinter import messagebox

BASE = Path(__file__).resolve().parent
APP = BASE / 'app.py'
LOG = BASE / 'SolarTrack_Server.log'
URL = 'http://127.0.0.1:8501'

try:
    log = open(LOG, 'a', encoding='utf-8')
    flags = 0
    if sys.platform == 'win32':
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
    subprocess.Popen(
        [sys.executable, '-m', 'streamlit', 'run', str(APP),
         '--server.headless', 'true', '--server.address', '127.0.0.1',
         '--server.port', '8501', '--browser.gatherUsageStats', 'false'],
        cwd=str(BASE), stdout=log, stderr=subprocess.STDOUT,
        creationflags=flags, close_fds=True
    )
    ready = False
    for _ in range(60):
        try:
            with urllib.request.urlopen(URL, timeout=1) as response:
                if response.status == 200:
                    ready = True
                    break
        except Exception:
            time.sleep(1)
    if ready:
        webbrowser.open(URL)
    else:
        root = tk.Tk(); root.withdraw()
        messagebox.showerror('SolarTrack could not start',
            f'SolarTrack did not become ready. Please check the log file:\n{LOG}')
        root.destroy()
except Exception as exc:
    root = tk.Tk(); root.withdraw()
    messagebox.showerror('SolarTrack launcher error', str(exc))
    root.destroy()
