@echo off
rem AbarrotesPOS: instala todo la primera vez y abre el tablero.
rem Uso: doble clic en este archivo, o en una terminal: iniciar.bat
rem       iniciar.bat demo    -> ademas corre la demo "cerrar la caja del dia"
chcp 65001 >nul
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [X] No encuentro Python. Instala Python 3.11, 3.12 o 3.13 desde python.org
  echo     y marca la casilla "Add python.exe to PATH". Luego vuelve a correr esto.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creando el entorno .venv ...
  python -m venv .venv || goto :error
  echo [2/4] Instalando dependencias, tarda unos minutos la primera vez ...
  ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :error
) else (
  echo [1-2/4] Entorno ya instalado.
)

echo [3/4] Corriendo el pipeline bronce - plata - oro ...
".venv\Scripts\python.exe" -m pipeline.ejecutar || goto :error

if /i "%1"=="demo" (
  ".venv\Scripts\python.exe" -m demo.caja_del_dia || goto :error
)

echo [4/4] Abriendo el tablero en el navegador. Para cerrarlo: Ctrl + C en esta ventana.
".venv\Scripts\python.exe" -m streamlit run tablero/app.py
exit /b 0

:error
echo.
echo [X] Algo fallo arriba. Copia el mensaje de error y revisa INSTALAR.md, seccion "Si algo falla".
pause
exit /b 1
