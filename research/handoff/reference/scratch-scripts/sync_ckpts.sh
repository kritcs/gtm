#!/bin/zsh
# Every 20 min: copy latest checkpoints/logs from the Colab VM; log every attempt. Stops when all 4 hit step 20000.
export SSL_CERT_FILE=$(/Users/peemmac/gtm/research/.venv/bin/python -c "import certifi; print(certifi.where())")
C=/Users/peemmac/gtm/research/.venv/bin/colab
R=/Users/peemmac/gtm/research/runs
LOG=/private/tmp/claude-501/-Users-peemmac-gtm/e9bee79f-508d-4ce6-b36d-772eb4e32b30/scratchpad/sync.log
RUNS=(pfn_v1 pfn_v1_nf pfn_v2 pfn_tok)
for i in $(seq 1 30); do
  sleep 1200
  echo "--- $(date +%H:%M) attempt $i" >> $LOG
  done_all=1
  for r in $RUNS; do
    mkdir -p $R/$r.sync
    for f in model.pt log.jsonl config.json; do $C download -s pfn-r /content/runs/$r/$f $R/$r.sync/$f >> $LOG 2>&1; done
    step=$(tail -n1 $R/$r.sync/log.jsonl 2>/dev/null | grep -o '"step": [0-9]*' | grep -o '[0-9]*$')
    echo "$r step=${step:-none}" >> $LOG
    [ "${step:-0}" = "20000" ] || done_all=0
  done
  if [ $done_all = 1 ]; then
    for r in $RUNS; do rm -rf $R/$r; cp -r $R/$r.sync $R/$r; done
    $C stop -s pfn-r >> $LOG 2>&1; echo "ALL DONE, session stopped $(date +%H:%M)" >> $LOG; exit 0
  fi
done
echo "gave up after 30 attempts $(date +%H:%M)" >> $LOG