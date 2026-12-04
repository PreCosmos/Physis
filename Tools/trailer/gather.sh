#!/bin/sh
# gather.sh: for each level named in gather.txt ("Level x,y x,y ..."), opens it in the GUI editor, probes the ground at
# those points (cm) and writes the level's inventory. Results: Saved/Trailer/v2/scout/floor_<Level>.json, inventory_L_<Level>.json
cd "/mnt/Games/Unreal Projects/Physis"
while read level points; do
  [ -z "$level" ] && continue
  python3 Tools/trailer/open_map.py /Game/Levels/L_$level > /dev/null || { echo "$level: could not open"; continue; }
  sleep 22
  list=$(echo "$points" | sed 's/ /),(/g')
  python3 Tools/trailer/tt.py "t.floor([($list)])" > Saved/Trailer/v2/scout/floor_$level.json
  python3 Tools/trailer/tt.py "t.inventory()" > /dev/null
  echo "$level done $(date +%T)"
done < Tools/trailer/gather.txt
python3 Tools/trailer/open_map.py /Engine/Maps/Entry > /dev/null
echo ALL_DONE
