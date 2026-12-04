#!/bin/sh
# render_all.sh PRESET SCENE... (the finale: Tools/finale/render.sh): renders each level's sequence in turn (two tries each: a level being saved by another
# session at that moment fails to load). A watchdog stops a render, never the GUI editor, if the machine runs out of
# memory (the editor beside it holds about 10 GB). Progress: Saved/Finale/render_all.log
cd "/mnt/Games/Unreal Projects/Physis" || exit 1
preset=$1; shift
log=${RENDER_LOG:-Saved/Finale/render_all.log}; : > $log
( while sleep 5; do
    avail=$(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo); swapfree=$(awk '/SwapFree/ {print int($2/1024)}' /proc/meminfo)
    if [ "$avail" -lt 1200 ] && [ "$swapfree" -lt 3000 ]; then
      pid=$(pgrep -f -- "-MoviePipelineConfig" | head -1)
      [ -n "$pid" ] && { echo "WATCHDOG: $avail MB free, stopping render $pid" >> $log; kill $pid; }
    fi
  done ) &
dog=$!
for level in "$@"; do
  for try in 1 2; do
    r=$(Tools/finale/render.sh $level $preset)
    echo "$level try $try: $r $(date +%T) avail $(awk '/MemAvailable/ {print int($2/1024)}' /proc/meminfo) MB" >> $log
    case "$r" in "exit 0"*) break;; esac
  done
done
kill $dog 2>/dev/null
echo ALL_RENDERED >> $log
