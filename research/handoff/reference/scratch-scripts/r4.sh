cd /content/gtm
P="research/scripts/train_pfn.py --random-seg --graph --steps 20000 --log-every 500"
python -u \$P --no-founder --seed 1 --out /content/runs/pfn_v0g_nf > /content/v0g_nf.log 2>&1 &
python -u \$P --seed 2 --out /content/runs/pfn_v0g_s2 > /content/v0g_s2.log 2>&1 &
wait