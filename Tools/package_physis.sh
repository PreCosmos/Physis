#!/bin/bash
# Cooks and packages Physis for Linux (Shipping) into Build/Linux.
# Close the Unreal editor first: cooking alongside it can run out of memory.
# The Steam plugin makes this a project with its own editor target, so UAT builds PhysisEditor first.
# Run it from an ASCII path (~/PhysisProject symlink): the ONNX runtime used while cooking cannot open
# files under the Greek 'Έγγραφα' folder. -NoUBA keeps the build accelerator from tripping over the symlink.
# -IgnoreCookErrors: the only cook "errors" are the editor failing to find /usr/bin/git, which is not installed.
# The whole output goes to Saved/package_linux.log; the script fails if the cook crashed or stalled (exit code 2 or more).
# Only the game's own maps are cooked; keep this list in step with MapsToCook in DefaultGame.ini.
set -e -o pipefail
cd "$(dirname "$0")/.."
ENGINE="$HOME/UnrealEngine/Linux_Unreal_Engine_5.9.0_preview-1"
"$ENGINE/Engine/Build/BatchFiles/RunUAT.sh" BuildCookRun \
    -project="$PWD/Physis.uproject" -platform=Linux -clientconfig=Shipping \
    -cook -map=/Game/Levels/L_MainMenu+/Game/Levels/L_BattleStation+/Game/Levels/L_CenterOfTheUniverse+/Game/Levels/L_Conclave+/Game/Levels/L_Grove+/Game/Levels/L_Arche+/Game/Levels/L_Halcyon+/Game/Levels/L_Hesper+/Game/Levels/L_Morrow+/Game/Levels/L_Asteria+/Game/Levels/L_Threshold+/Game/Levels/L_Ardent+/Game/Levels/L_Aithra+/Game/Levels/L_Fallow+/Game/Levels/L_Eschatia+/Game/Levels/L_Mneme+/Game/Levels/L_Finale -build -stage -pak -iostore -package -archive -archivedirectory="$PWD/Build" \
    -ubtargs="-NoUBA" -IgnoreCookErrors -nop4 -utf8output 2>&1 | tee "$PWD/Saved/package_linux.log"
if grep -qE "to run UnrealEditor-Cmd, ExitCode=([2-9]|1[0-9]|-)|Cook stalled|=== Critical error: ===" "$PWD/Saved/package_linux.log"; then
    echo "COOK FAILED: the cook crashed or stalled, see Saved/package_linux.log" >&2
    exit 1
fi
# Lets the packaged build find Steam when launched outside the Steam client.
echo 4673680 > "$PWD/Build/Linux/steam_appid.txt"
echo "Packaged to $PWD/Build/Linux"
