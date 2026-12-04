#!/bin/sh
# render.sh SCENE [PRESET]: renders /Game/Finale/Seq/SEQ_F_<SCENE> with Movie Render Queue in a windowless game process (as
# Tools/trailer/render.sh does for the trailers; park the GUI editor on /Engine/Maps/Entry first). Frames land in
# Saved/Finale/frames/SEQ_F_<SCENE>/<shot>.NNNN.jpeg; log in Saved/Finale/render_<SCENE>.log. The process gets its
# own MCP port (8017) so it does not take the GUI editor's calls.
cd "/mnt/Games/Unreal Projects/Physis" || exit 1
scene=$1; preset=${2:-MRQ_Finale}
map=$(python3 -c "import sys; sys.path.insert(0, 'Tools/finale'); import finale_shots as f; print(f.LEVELS['$scene']['map'])")
out="Saved/Finale/frames/SEQ_F_$scene"; rm -rf "$out"; mkdir -p "$out"
"$HOME/UnrealEngine/Linux_Unreal_Engine_5.9.0_preview-1/Engine/Binaries/Linux/UnrealEditor" "$PWD/Physis.uproject" "$map" -game \
  -LevelSequence="/Game/Finale/Seq/SEQ_F_$scene" -MoviePipelineConfig="/Game/Finale/Seq/$preset" \
  -windowed -ResX=1280 -ResY=720 -RenderOffscreen -nosteam -nosound -nosplash -NoLoadingScreen -unattended -ModelContextProtocolPort=8017 -stdout > "Saved/Finale/render_$scene.log" 2>&1
code=$?; mv Saved/Finale/frames/*.jpeg "$out"/ 2>/dev/null; echo "exit $code frames $(ls "$out" | wc -l)"
