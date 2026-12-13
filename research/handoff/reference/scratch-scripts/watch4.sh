#!/bin/zsh
# Colab keepalive (every 4 min) + checkpoint sync + local memory guard (kill local job if free < 15%).
SESS=pfn-4d; RUNS=(pfn_v0g_nf pfn_v0g_s2)
export SSL_CERT_FILE=$(/Users/peemmac/gtm/research/.venv/bin/python -c "import certifi; print(certifi.where())")
C=/Users/peemmac/gtm/research/.venv/bin/colab; R=/Users/peemmac/gtm/research/runs
LOG=/private/tmp/claude-501/-Users-peemmac-gtm/e9bee79f-508d-4ce6-b36d-772eb4e32b30/scratchpad/watch4d.log
T(){ perl -e 'alarm shift; exec @ARGV' "$@"; }
miss=0
for i in $(seq 1 200); do
  sleep 240
  free=$(memory_pressure | tail -1 | grep -o '[0-9]*%' | tr -d %)
  if [ "${free:-100}" -lt 15 ]; then pkill -f "out runs/local_v0g"; echo "$(date +%H:%M) MEMORY GUARD: free ${free}% -> killed local job" >> $LOG; fi
  s=$(T 90 $C ssh -s $SESS -- 'echo procs $(ps aux | grep -c "[t]rain_pfn"); for r in pfn_v0g_nf pfn_v0g_s2; do echo "$r $(tail -n1 /content/runs/$r/log.jsonl 2>/dev/null | grep -o "\"step\": [0-9]*")"; done' < /dev/null 2>&1 | grep -v "authoriz\|https://accounts\|Enter the\|Aborted\|^$")
  echo "--- $(date +%H:%M) free=${free}% local=$(grep -o '"step": [0-9]*' /private/tmp/claude-501/-Users-peemmac-gtm/e9bee79f-508d-4ce6-b36d-772eb4e32b30/scratchpad/local_v0g.log | tail -1)\n$s" >> $LOG
  if echo "$s" | grep -q "not found\|No active"; then echo "SESSION LOST" >> $LOG; tail -6 $LOG; exit 1; fi
  echo "$s" | grep -q "procs" && miss=0 || miss=$((miss+1))
  if [ $miss -ge 4 ]; then echo "UNREACHABLE x4" >> $LOG; tail -6 $LOG; exit 3; fi
  if (( i % 5 == 0 )) || echo "$s" | grep -q "procs 0"; then
    for r in $RUNS; do mkdir -p $R/$r.sync; for f in model.pt log.jsonl config.json; do T 300 $C download -s $SESS /content/runs/$r/$f $R/$r.sync/$f < /dev/null >> $LOG 2>&1; done; done
  fi
  if [ $(echo "$s" | grep -c '"step": 20000') -ge 2 ]; then
    for r in $RUNS; do for f in model.pt log.jsonl; do T 300 $C download -s $SESS /content/runs/$r/$f $R/$r.sync/$f < /dev/null >> $LOG 2>&1; done; rm -rf $R/$r; cp -r $R/$r.sync $R/$r; done
    T 60 $C stop -s $SESS < /dev/null >> $LOG 2>&1; echo "COLAB DONE, stopped" >> $LOG; tail -6 $LOG; exit 0
  fi
  if echo "$s" | grep -q "procs 0"; then echo "PROCS DIED before 20000; session left up" >> $LOG; tail -8 $LOG; exit 2; fi
done