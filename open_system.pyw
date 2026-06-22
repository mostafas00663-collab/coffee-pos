import subprocess
import sys
import os
import time
import threading
import tkinter as tk
from tkinter import messagebox

script_dir = os.path.dirname(os.path.abspath(__file__))
main_path  = os.path.join(script_dir, "main.py")

def launch():
    try:
        proc = subprocess.Popen(
            [sys.executable, main_path],
            cwd=script_dir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            creationflags=0x08000000  # CREATE_NO_WINDOW
        )

        # استنى ثانيتين — لو مات بسرعة اعرض الخطأ
        time.sleep(2)
        if proc.poll() is not None:
            _, err = proc.communicate()
            msg = err.decode("utf-8", errors="replace").strip()
            if not msg:
                msg = "السيستم اتقفل بدون رسالة خطأ."
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("خطأ في التشغيل", msg)
            root.destroy()
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("خطأ في التشغيل", str(e))
        root.destroy()

t = threading.Thread(target=launch, daemon=True)
t.start()
t.join()
