$ErrorActionPreference = 'Stop'
$Source = $PSScriptRoot
if (!(Test-Path -LiteralPath (Join-Path $Source 'Doencaplay.exe')) -or !(Test-Path -LiteralPath (Join-Path $Source '_internal'))) {
    throw 'Extraia o ZIP completo antes de instalar.'
}
$Base = Join-Path $env:LOCALAPPDATA 'Doencaplay\releases'
$Destination = Join-Path $Base ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Force -Path $Destination | Out-Null
try {
    Get-ChildItem -LiteralPath $Source -Force | Copy-Item -Destination $Destination -Recurse -Force
    $Programs = [Environment]::GetFolderPath('Programs')
    $Shell = New-Object -ComObject WScript.Shell
    $Shortcut = $Shell.CreateShortcut((Join-Path $Programs 'Doencaplay.lnk'))
    $Shortcut.TargetPath = Join-Path $Destination 'Doencaplay.exe'
    $Shortcut.WorkingDirectory = $Destination
    $Shortcut.Save()
} catch {
    Remove-Item -LiteralPath $Destination -Recurse -Force
    throw
}
Write-Host 'Instalado. Abra Doencaplay pelo menu Iniciar.'
