@echo off
setlocal
cd /d "%~dp0"
echo [1/2] Instalando dependencias ligeras de Python (Pillow, pypdf)...
python -m pip install -r requirements.txt
if errorlevel 1 (
  echo Revisa que Python 3.10+ este en PATH.
  pause
  exit /b 1
)
echo [2/2] Ejecutando prueba automatica de verificacion (--smoke-test)...
python -X utf8 "SkillsHub.pyw" --smoke-test --sin-portapapeles
if errorlevel 1 (
  pause
  exit /b 1
)
echo [LISTO] Skills Hub preparado. Ejecuta Abrir_Skills_Hub.cmd para abrir la interfaz.
