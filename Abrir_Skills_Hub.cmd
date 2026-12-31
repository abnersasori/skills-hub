@echo off
setlocal
cd /d "%~dp0"
where pythonw >nul 2>nul
if %errorlevel%==0 (
  start "" pythonw "%~dp0SkillsHub.pyw" %*
) else (
  start "" python "%~dp0SkillsHub.pyw" %*
)
