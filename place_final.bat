@echo off
setlocal
cd /d "%~dp0"
powershell.exe -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $target='D:\Vision-Guide\Vision_Guide_Final'; if (Test-Path -LiteralPath $target) {throw 'Destination already exists. No files copied.'}; $source=(Get-Location).Path; Copy-Item -LiteralPath $source -Destination $target -Recurse -Force; Get-ChildItem -LiteralPath $source -File -Recurse -Force | ForEach-Object { $new=Join-Path $target $_.FullName.Substring($source.Length+1); if ((Get-FileHash -LiteralPath $_.FullName).Hash -ne (Get-FileHash -LiteralPath $new).Hash) {throw $new} }; Write-Host 'Copy verified' $target"
if errorlevel 1 (
  pause
  exit /b 1
)
echo Launch with D:\Vision-Guide\Vision_Guide_Final\run.bat
pause
