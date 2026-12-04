#!/bin/sh
# editor.sh [MAP]     : starts the recorder's own editor and waits until it answers; editor.sh quit asks it to close.
#   no window (-RenderOffscreen): nothing on the desktop, no stray input, and no dependence on a window being shown
#       (a GUI editor whose window was minimised could not present and drew one frame a second);
#   the game's sound rendered frame by frame (-DeterministicAudio), see pie_core.py;
#   its own control port: every tool reaches it with UE_MCP_PORT=8023 in the environment, so a GUI editor the author
#       starts meanwhile (port 8000) is never driven by the recorder.
# Do not run it while another editor holds a big level: the machine has 31 GB.
cd "/mnt/Games/Unreal Projects/Physis"; E="$HOME/UnrealEngine/Linux_Unreal_Engine_5.9.0_preview-1"; export UE_MCP_PORT=8023
# its process, found by name and then by its own arguments (pgrep -f would also match the shell that runs this script)
running() { for p in $(pgrep -x UnrealEditor); do tr '\0' ' ' < /proc/$p/cmdline | grep -q "McpPort8023Marker" && return 0; done; return 1; }
if [ "$1" = quit ]; then
  UE_TIMEOUT=20 python3 Saved/Grove/pie/pie.py "unreal.SystemLibrary.quit_editor()" >/dev/null 2>&1
  n=0; while running && [ $n -lt 60 ]; do sleep 2; n=$((n+1)); done
  running && echo STILL_RUNNING || echo CLOSED; exit 0
fi
if running; then echo "already running"; exit 0; fi
mkdir -p Saved/Trailer/gameplay
nohup "$E/Engine/Binaries/Linux/UnrealEditor" "$PWD/Physis.uproject" "${1:-/Engine/Maps/Entry}" -RenderOffscreen -DeterministicAudio \
  -ModelContextProtocolStartServer -ModelContextProtocolPort=8023 -McpPort8023Marker -nosteam -nosplash -unattended > Saved/Trailer/gameplay/editor.out 2>&1 &
sleep 10; n=0
until timeout 10 python3 Tools/unreal_mcp.py call list_toolsets >/dev/null 2>&1 || ! running || [ $n -gt 200 ]; do sleep 3; n=$((n+1)); done
running && echo MCP_UP || echo EDITOR_DIED
