#!/bin/sh
# play.sh        : starts Play on the map open in the editor, ready for rec.py; play.sh stop ends it.
# The editor must have been started with -DeterministicAudio (UE_ARGS=-DeterministicAudio Saved/AuditTools/relaunch.sh MAP).
# The fixed frame step is set BEFORE Play starts: the offline audio device takes the frame time it finds when it is
# made and renders that much sound on every engine frame from then on (with a step that was not 1/60 s the recorded
# sound ran half as long again as the pictures).
cd "/mnt/Games/Unreal Projects/Physis"; PIE="python3 Saved/Grove/pie/pie.py"
if [ "$1" = stop ]; then
  sh Saved/Grove/pie/stop.sh
  $PIE "ew = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.SystemLibrary.execute_console_command(ew, 't.OverrideFPS 0')
unreal.SystemLibrary.execute_console_command(ew, 'Slate.bAllowThrottling 1')
unreal.SystemLibrary.execute_console_command(ew, 'Slate.bAllowNotifications 1')
R['stopped'] = True"
  exit 0
fi
$PIE "ew = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()
unreal.find_object(None, '/Script/UnrealEd.Default__EditorPerformanceSettings').set_editor_property('bThrottleCPUWhenNotForeground', False)
unreal.SystemLibrary.execute_console_command(ew, 't.OverrideFPS 60')
unreal.SystemLibrary.execute_console_command(ew, 'Slate.bAllowThrottling 0')
unreal.SystemLibrary.execute_console_command(ew, 'Slate.bAllowNotifications 0')
R['map'] = ew.get_name()"
sleep 2
sh Saved/Grove/pie/start.sh
$PIE < Saved/Creatures/alive.py
# a level speaks as she arrives and shows the line: let that pass before any clip begins
n=0; until $PIE "R['t'] = unreal.GameplayStatics.get_time_seconds(W) > ${PLAY_WAIT:-9}" | grep -q True || [ $n -gt 60 ]; do sleep 2; n=$((n+1)); done
