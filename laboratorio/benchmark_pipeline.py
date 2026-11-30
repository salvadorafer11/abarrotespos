"""Benchmark del pipeline — E3, Análisis Estadístico (tareas A1 y A2).

Mide, por corrida, las tres métricas que pide la rúbrica:
  * tiempo de ejecución (segundos de reloj),
  * memoria pico (asignaciones de Python, con tracemalloc),
  * errores: filas que caen en cuarentena por fallar la puerta de calidad.

Cada corrida se guarda como un renglón en ``laboratorio/resultados/benchmark.csv``
con una columna ``version`` (``antes`` / ``despues``). Después, ``analisis_optimizacion.py``
empareja las réplicas de las dos versiones y corre la prueba pareada.

Uso
---
    # 1) ANTES de que Julio optimice (foto base, con el código de hoy):
    python -m laboratorio.benchmark_pipeline --version antes --replicas 12

    # 2) DESPUÉS de que Julio integre su optimización J3:
    python -m laboratorio.benchmark_pipeline --version despues --replicas 12

Regla de oro de la medición (si no, la comparación no vale):
las dos versiones se miden en la MISMA máquina, con las MISMAS réplicas y sin otros
programas abiertos. Es el mismo problema de bloqueo que ya trabajamos en el
experimento factorial de E2: si mezclas máquinas, el ruido se come la señal.
"""

from __future__ import annotations

import argparse
import gc
import importlib
import platform
import time
import tracemalloc
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

RESULTADOS = Path(__file__).resolve().parent / "resultados"
CSV = RESULTADOS / "benchmark.csv"

COLUMNAS = [
    "version", "repeticion", "maquina", "segundos", "memoria_pico_mb",
    "filas_plata", "filas_cuarentena", "errores_validacion", "python", "momento_utc",
]


def _una_corrida(main, repeticion: int, version: str, maquina: str) -> dict:
    """Corre el pipeline una vez sobre una carpeta temporal y mide tiempo y memoria."""
    with TemporaryDirectory(prefix="bench_") as tmp:
        gc.collect()
        gc.disable()                 # que el recolector no meta ruido al cronómetro
        tracemalloc.start()
        tracemalloc.reset_peak()
        inicio = time.perf_counter()
        reporte = main(base=tmp)     # plata -> puerta de calidad -> oro, escrito en tmp
        segundos = time.perf_counter() - inicio
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        gc.enable()
    cuarentena = int(reporte.get("ventas_en_cuarentena", 0))
    return {
        "version": version,
        "repeticion": repeticion,
        "maquina": maquina,
        "segundos": round(segundos, 4),
        "memoria_pico_mb": round(pico / 1e6, 2),
        "filas_plata": int(reporte.get("ventas_en_plata", 0)),
        "filas_cuarentena": cuarentena,
        "errores_validacion": cuarentena,
        "python": platform.python_version(),
        "momento_utc": datetime.now(UTC).isoformat(timespec="seconds"),
    }


def correr(version: str, replicas: int, calentamiento: int, maquina: str) -> pd.DataFrame:
    from pipeline import ejecutar
    importlib.reload(ejecutar)       # mide el código que está EN DISCO ahora mismo
    main = ejecutar.main

    print(f"Calentando ({calentamiento} corrida[s] que no se guardan)…", flush=True)
    for _ in range(calentamiento):
        _una_corrida(main, -1, version, maquina)

    filas = []
    for i in range(1, replicas + 1):
        fila = _una_corrida(main, i, version, maquina)
        filas.append(fila)
        print(f"  [{version}] corrida {i:>2}/{replicas}: "
              f"{fila['segundos']:>6.2f} s · {fila['memoria_pico_mb']:>6.1f} MB · "
              f"cuarentena {fila['filas_cuarentena']}", flush=True)
    return pd.DataFrame(filas, columns=COLUMNAS)


def guardar(df_nuevo: pd.DataFrame, version: str) -> None:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    if CSV.exists():
        previo = pd.read_csv(CSV)
        previo = previo[previo["version"] != version]   # reemplaza la versión que se repite
        df = pd.concat([previo, df_nuevo], ignore_index=True)
    else:
        df = df_nuevo
    df.to_csv(CSV, index=False)


def resumen(df: pd.DataFrame, version: str) -> None:
    print(f"\n=== Resumen '{version}' ({len(df)} réplicas) ===")
    print(f"  tiempo : media {df['segundos'].mean():.2f} s  "
          f"(min {df['segundos'].min():.2f}, max {df['segundos'].max():.2f}, "
          f"desv {df['segundos'].std(ddof=1):.2f})")
    print(f"  memoria: media {df['memoria_pico_mb'].mean():.1f} MB  "
          f"(desv {df['memoria_pico_mb'].std(ddof=1):.1f})")
    print(f"  errores: {int(df['filas_cuarentena'].sum())} filas en cuarentena en total")
    print(f"\nGuardado en {CSV}")
    print("Siguiente paso: cuando exista 'antes' y 'despues', corre")
    print("  python -m laboratorio.analisis_optimizacion")


def main() -> None:
    ap = argparse.ArgumentParser(description="Benchmark del pipeline AbarrotesPOS (E3).")
    ap.add_argument("--version", required=True,
                    help="etiqueta de la medición: 'antes', 'despues' (o la que quieras comparar)")
    ap.add_argument("--replicas", type=int, default=12,
                    help="corridas que sí se guardan (default 12)")
    ap.add_argument("--calentamiento", type=int, default=1,
                    help="corridas de calentamiento que NO se guardan (default 1)")
    ap.add_argument("--maquina", default=platform.node() or "desconocida",
                    help="nombre de esta máquina (para no mezclar mediciones)")
    args = ap.parse_args()

    df = correr(args.version, args.replicas, args.calentamiento, args.maquina)
    guardar(df, args.version)
    resumen(df, args.version)


if __name__ == "__main__":
    main()
