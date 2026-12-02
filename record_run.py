#!/usr/bin/env python3
"""Live screen viewer for the Upoch bounty run.

Opens a real X11 window on DISPLAY :99 and streams the genuine stdout of
run-bounty.mjs into it live as the run executes. Recorded with
ffmpeg x11grab -> demo.mp4. Nothing is faked: every line shown is real
output of the run, in real time.
"""
import os
import subprocess
import sys
import threading
import tkinter as tk

ROOT = os.path.dirname(os.path.abspath(__file__))

root = tk.Tk()
root.title("Seatbelt Agent — Nomad x Upoch bounty (testnet)")
root.geometry("1280x800")
root.configure(bg="#0d1117")

header = tk.Label(
    root,
    text="Seatbelt Agent — Nomad x Upoch bounty  |  Robinhood Chain testnet (46630)  |  $ node run-bounty.mjs",
    bg="#0d1117", fg="#58a6ff", font=("DejaVu Sans Mono", 13, "bold"),
    anchor="w", padx=10, pady=8,
)
header.pack(fill="x")

text = tk.Text(
    root, bg="#0d1117", fg="#e6edf3", insertbackground="#e6edf3",
    font=("DejaVu Sans Mono", 12), wrap="word", padx=10, pady=6,
)
text.pack(fill="both", expand=True)
text.insert("end", "Starting bounty run…\n")
text.see("end")

env = dict(os.environ)
env["UPOCH_HOME"] = os.path.join(ROOT, ".upoch")
env["PAYEE_ADDRESS"] = "0xB75D84DeA033f44e93f44bB5EC5C4B00FCEE820B"
env["ATTACKER_ADDRESS"] = "0x0DECE064E4Bdd8073c04014C21696467902bb425"
env["PAY_OP_ID"] = "pay-normal-2"
env["BAD_OP_ID"] = "pay-bad-2"

proc = subprocess.Popen(
    ["node", "run-bounty.mjs"],
    cwd=ROOT, env=env,
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    text=True, bufsize=1,
)

def pump():
    for line in proc.stdout:
        text.insert("end", line)
        text.see("end")
        root.update_idletasks()
    rc = proc.wait()
    text.insert("end", f"\n[run finished, exit code {rc}]\n")
    text.see("end")
    # keep the final screen visible for the recording, then close
    root.after(8000, root.destroy)

threading.Thread(target=pump, daemon=True).start()
root.mainloop()
sys.exit(proc.poll() or 0)
