@echo off
rem Double-click inside the WinBoat VM: a fixed 32 GB page file for the Windows cook (set_pagefile.bat auto undoes it).
rem Restart Windows afterwards. Log: \\host.lan\Data\PhysisWin\vm_pagefile.log
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0set_pagefile.ps1" %1
