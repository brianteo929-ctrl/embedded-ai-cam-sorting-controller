"""Operator-triggered snapshots with a square-crop guide; no stream or motion controls."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from PIL import Image, ImageTk

import capture
import diagnose_camera

FRAME_SIZE = (320, 240)
CROP = (40, 0, 280, 240)


class FramingPreview:
    def __init__(self, root, evidence_root, reference=None, runner=diagnose_camera.run):
        self.root, self.evidence_root, self.runner = root, Path(evidence_root), runner
        self.events = queue.Queue()
        self.busy = False
        self.photo = None
        self.last_output = None
        root.title("Waste sorter - framing preview")
        root.resizable(False, False)
        scale = min(2.0, (root.winfo_screenheight()-290)/240, (root.winfo_screenwidth()-80)/320)
        self.width, self.height = int(320*scale), int(240*scale)
        panel = ttk.Frame(root, padding=16)
        panel.pack()
        ttk.Label(panel, text="Check the camera framing", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        ttk.Label(panel, text="Connect this laptop to ESP32-CAM-MB. Close browser previews.\n"
                  "Keep the camera fixed and motors/VMOT disconnected.", font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 8))
        self.caption = ttk.Label(panel, text="No image yet. Take a snapshot when the scene is ready.")
        self.caption.pack(anchor="w", pady=(0, 4))
        self.canvas = tk.Canvas(panel, width=self.width, height=self.height, background="#17212b", highlightthickness=0)
        self.canvas.pack()
        self.draw_guide()
        ttk.Label(panel, text="Fit both whole objects inside the yellow box, leaving a small margin.\n"
                  "Place the folded paper beside the cup with a gap; keep hands out of view.",
                  font=("Segoe UI", 10)).pack(anchor="w", pady=8)
        buttons = ttk.Frame(panel)
        buttons.pack(fill="x")
        self.take = ttk.Button(buttons, text="Take snapshot", command=self.take_snapshot)
        self.take.pack(side="left", padx=(0, 12), ipadx=18, ipady=5)
        self.finish = ttk.Button(buttons, text="Finish", command=self.close)
        self.finish.pack(side="left", ipadx=18, ipady=5)
        self.status = tk.Label(panel, text="Each click saves one diagnostic photo. Nothing is added to training.",
                               justify="left", anchor="w", wraplength=self.width, height=3, font=("Segoe UI", 9))
        self.status.pack(fill="x", pady=(6, 0))
        if reference:
            self.show_image(Path(reference))
            self.caption.config(text="Saved reference only - take a new snapshot after adjusting the scene.")
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.after(100, self.poll)

    def draw_guide(self):
        left, top, right, bottom = (CROP[0]*self.width/320, 1, CROP[2]*self.width/320, self.height-1)
        self.canvas.create_rectangle(0, 0, left, self.height, fill="#000000", stipple="gray50", outline="")
        self.canvas.create_rectangle(right, 0, self.width, self.height, fill="#000000", stipple="gray50", outline="")
        self.canvas.create_rectangle(left, top, right, bottom, outline="#ffd54f", width=3)

    def show_image(self, path):
        capture.validate_jpeg(path.read_bytes(), *FRAME_SIZE)
        with Image.open(path) as image:
            self.photo = ImageTk.PhotoImage(image.resize((self.width, self.height), Image.Resampling.NEAREST), master=self.root)
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
        self.draw_guide()

    def take_snapshot(self):
        if self.busy:
            return
        self.busy = True
        self.take.state(["disabled"])
        self.finish.state(["disabled"])
        self.status.config(text="Checking status and taking one snapshot (up to ten seconds)...", foreground="#263238")
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        output = self.evidence_root / (stamp+"-framing")
        threading.Thread(target=self.work, args=(output,), daemon=True).start()

    def work(self, output):
        try:
            result = self.runner(output, emit=lambda _: None)
            report = json.loads((output / "report.json").read_text(encoding="utf-8"))
            self.events.put((result, output, report.get("error", "Snapshot failed")))
        except Exception as error:
            self.events.put((1, output, f"Diagnostic failed ({type(error).__name__})"))

    def poll(self):
        try:
            result, output, error = self.events.get_nowait()
        except queue.Empty:
            pass
        else:
            self.busy = False
            self.take.state(["!disabled"])
            self.finish.state(["!disabled"])
            if result == 0:
                try:
                    self.show_image(output / "snapshot.jpg")
                    self.last_output = output
                    self.caption.config(text="Camera snapshot saved at "+datetime.now().strftime("%H:%M:%S"))
                    self.status.config(text="Photo saved. Adjust objects, then click again if needed. When satisfied, click Finish and reconnect normal Wi-Fi.", foreground="#1b5e20")
                except (OSError, ValueError) as failure:
                    result, error = 1, f"Cannot display snapshot ({type(failure).__name__})"
            if result != 0:
                self.caption.config(text="Capture failed - any image still shown is from an earlier snapshot.")
                self.status.config(text=error+". No automatic retry. Finish and report the error if the connection dropped.", foreground="#a01824")
        self.root.after(100, self.poll)

    def close(self):
        if self.busy:
            self.status.config(text="Wait for the current bounded snapshot request to finish before closing.")
            return
        self.root.destroy()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args(argv)
    root = tk.Tk()
    root.withdraw()
    try:
        with capture.collection_lock(capture.REPO / "captures"):
            FramingPreview(root, capture.REPO / "build/camera-diagnostics", args.reference)
            root.deiconify()
            root.mainloop()
    except (OSError, ValueError) as error:
        messagebox.showerror("Camera setup stopped", str(error), parent=root)
        root.destroy()
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
