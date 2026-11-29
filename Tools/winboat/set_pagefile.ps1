# Gives the WinBoat VM a fixed 32 GB page file on C:, so the Windows cook of Physis does not run out of commit
# memory (on 2026-11-29 it stalled with 1.7 GB free under a 16 GB VM). Takes effect after Windows restarts.
#   set_pagefile.bat        32 GB page file
#   set_pagefile.bat auto   back to the Windows default (system-managed)
# Log: \\host.lan\Data\PhysisWin\vm_pagefile.log
param([string]$Mode = 'fixed')
$ErrorActionPreference = 'Stop'

$admin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole(
    [Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $admin) {
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" $Mode"
    exit
}

$log = '\\host.lan\Data\PhysisWin\vm_pagefile.log'
try { Start-Transcript -Path $log -Force | Out-Null } catch { $log = "$env:TEMP\physis_pagefile.log"; Start-Transcript -Path $log -Force | Out-Null }

try {
    $cs = Get-CimInstance Win32_ComputerSystem
    Write-Host "Before: automatic page file = $($cs.AutomaticManagedPagefile)"
    Get-CimInstance Win32_PageFileSetting | ForEach-Object { Write-Host "  $($_.Name) $($_.InitialSize)-$($_.MaximumSize) MB" }
    $free = [math]::Round((Get-PSDrive C).Free / 1GB, 1)
    Write-Host "Free on C: $free GB"

    if ($Mode -eq 'auto') {
        Get-CimInstance Win32_PageFileSetting | Remove-CimInstance
        Set-CimInstance -InputObject $cs -Property @{ AutomaticManagedPagefile = $true }
        Write-Host 'Page file is back to system-managed.'
    } else {
        if ($free -lt 40) { throw "Only $free GB free on C:, need about 40 GB for a 32 GB page file and the cook." }
        Set-CimInstance -InputObject $cs -Property @{ AutomaticManagedPagefile = $false }
        $pf = Get-CimInstance Win32_PageFileSetting | Where-Object { $_.Name -like 'C:*' } | Select-Object -First 1
        if (-not $pf) { $pf = New-CimInstance -ClassName Win32_PageFileSetting -Property @{ Name = 'C:\pagefile.sys' } }
        Set-CimInstance -InputObject $pf -Property @{ InitialSize = [uint32]32768; MaximumSize = [uint32]32768 }
        Write-Host 'Page file set to 32768 MB on C:.'
    }
    Get-CimInstance Win32_PageFileSetting | ForEach-Object { Write-Host "After: $($_.Name) $($_.InitialSize)-$($_.MaximumSize) MB" }
    Write-Host 'PAGEFILE DONE (restart Windows for it to take effect)'
} catch {
    Write-Host "PAGEFILE FAILED: $_" -ForegroundColor Red
}
Stop-Transcript | Out-Null
