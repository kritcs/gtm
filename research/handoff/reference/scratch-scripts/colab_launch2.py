# Runs several train_pfn.py jobs concurrently from a pinned commit on the Colab VM, streaming prefixed output.
import os, subprocess, sys, threading
COMMIT = "085b8ad"
JOBS = {"F ": "--steps 20000 --log-every 500 --seed 0 --out /content/runs/pfn_v0",
        "NF": "--steps 20000 --log-every 500 --seed 0 --no-founder --out /content/runs/pfn_v0_nf"}
if not os.path.exists("/content/gtm"):
    subprocess.run(["git", "clone", "-q", "https://github.com/kritcs/gtm", "/content/gtm"], check=True)
subprocess.run(["git", "-C", "/content/gtm", "fetch", "-q"], check=True)
subprocess.run(["git", "-C", "/content/gtm", "checkout", "-q", COMMIT], check=True)
import torch; print("torch", torch.__version__, torch.cuda.get_device_name(0), flush=True)
def run(tag, args):
    p = subprocess.Popen([sys.executable, "-u", "research/scripts/train_pfn.py", *args.split()], cwd="/content/gtm",
                         stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        print(f"[{tag}] {line}", end="", flush=True)
    print(f"[{tag}] exit {p.wait()}", flush=True)
ts = [threading.Thread(target=run, args=kv) for kv in JOBS.items()]
for t in ts: t.start()
for t in ts: t.join()
print("ALL DONE", flush=True)