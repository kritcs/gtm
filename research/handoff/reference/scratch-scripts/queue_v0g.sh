#!/bin/zsh
# Run the remaining round-4 models one at a time (three at once wired ~18 GB of 24 GB RAM).
cd /Users/peemmac/gtm/research
SP=/private/tmp/claude-501/-Users-peemmac-gtm/e9bee79f-508d-4ce6-b36d-772eb4e32b30/scratchpad
while pgrep -f "out runs/pfn_v0g " >/dev/null || pgrep -f "out runs/pfn_v0g$" >/dev/null; do sleep 60; done
caffeinate -is .venv/bin/python -u scripts/train_pfn.py --random-seg --graph --steps 20000 --log-every 500 --device mps --seed 1 --no-founder --out runs/pfn_v0g_nf > $SP/v0g_nf_local.log 2>&1
caffeinate -is .venv/bin/python -u scripts/train_pfn.py --random-seg --graph --steps 20000 --log-every 500 --device mps --seed 2 --out runs/pfn_v0g_s2 > $SP/v0g_s2_local.log 2>&1
echo QUEUE DONE