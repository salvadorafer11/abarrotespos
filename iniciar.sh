#!/usr/bin/env bash
# AbarrotesPOS: instala todo la primera vez y abre el tablero (Linux y macOS).
# Uso: ./iniciar.sh          ./iniciar.sh demo   (además corre la demo de la caja del día)
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null || { echo "[X] Instala Python 3.11, 3.12 o 3.13"; exit 1; }
if [ ! -x .venv/bin/python ]; then
  echo "[1/4] Creando el entorno .venv ..."
  "$PY" -m venv .venv
  echo "[2/4] Instalando dependencias ..."
  .venv/bin/python -m pip install --upgrade pip >/dev/null
  .venv/bin/python -m pip install -r requirements.txt
else
  echo "[1-2/4] Entorno ya instalado."
fi
echo "[3/4] Corriendo el pipeline bronce -> plata -> oro ..."
.venv/bin/python -m pipeline.ejecutar
if [ "${1:-}" = "demo" ]; then .venv/bin/python -m demo.caja_del_dia; fi
echo "[4/4] Abriendo el tablero. Para cerrarlo: Ctrl + C."
exec .venv/bin/python -m streamlit run tablero/app.py "${@:2}"
