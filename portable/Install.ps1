$ErrorActionPreference = 'Stop'
$source = $PSScriptRoot
$target = Join-Path $env:LOCALAPPDATA 'Programs\UTSCollisionWorkshop'
New-Item -ItemType Directory -Path $target -Force | Out-Null
if ([IO.Path]::GetFullPath($source) -ne [IO.Path]::GetFullPath($target)) {
    Get-ChildItem -LiteralPath $source | Copy-Item -Destination $target -Recurse -Force
}
$shell = New-Object -ComObject WScript.Shell
$desktop = [Environment]::GetFolderPath('Desktop')
$shortcut = $shell.CreateShortcut((Join-Path $desktop 'Collision Workshop.lnk'))
$shortcut.TargetPath = Join-Path $target 'runtime\pythonw.exe'
$shortcut.Arguments = '-E -s "' + (Join-Path $target 'editor.py') + '"'
$shortcut.WorkingDirectory = $target
$shortcut.Save()
Write-Host 'Installed Collision Workshop. Use the desktop shortcut to start.'
Read-Host 'Press Enter to close'
