# Runs research/scripts/train_pfn.py from a pinned commit on the Colab VM, streaming its output.
import os, subprocess, sys
COMMIT = os.environ.get("PFN_COMMIT", "f0cbe32")
ARGS = os.environ.get("PFN_ARGS", "--steps 200 --log-every 50 --out /content/runs/speed").split()
if not os.path.exists("/content/gtm"):
    subprocess.run(["git", "clone", "-q", "https://github.com/kritcs/gtm", "/content/gtm"], check=True)
subprocess.run(["git", "-C", "/content/gtm", "fetch", "-q"], check=True)
subprocess.run(["git", "-C", "/content/gtm", "checkout", "-q", COMMIT], check=True)
import torch; print("torch", torch.__version__, "cuda", torch.cuda.is_available(),
                   torch.cuda.get_device_name(0) if torch.cuda.is_available() else "", flush=True)
p = subprocess.Popen([sys.executable, "-u", "research/scripts/train_pfn.py", *ARGS], cwd="/content/gtm",
                     stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="", flush=True)
print("exit", p.wait(), flush=True)