"""Benchmark del pipeline — E3, Análisis Estadístico (tareas A1 y A2).

Mide, por réplica, las tres métricas que pide la rúbrica:
  * tiempo de ejecución (segundos de reloj),
  * memoria pico (asignaciones de Python, con tracemalloc),
  * errores: filas que caen en cuarentena por fallar la puerta de calidad.

**Por qué tiempo y memoria se miden por separado.** `tracemalloc` rastrea cada
asignación de memoria, y eso cuesta: medido en este proyecto, infla el tiempo de
ejecución **6.1x** (1.56 s reales → 9.49 s con el rastreador encendido). Si se midieran
juntos, el "tiempo" reportado sería el del medidor, no el del pipeline. Por eso cada
réplica hace **dos corridas**: una cronometrada con el rastreador apagado, y otra —solo
en las primeras réplicas— con el rastreador encendido para la memoria. La memoria es
prácticamente determinista (desviación 0.0 MB en 10 corridas), así que con pocas réplicas
basta; el tiempo sí varía, por eso lleva más.

Cada réplica se guarda como un renglón en ``laboratorio/resultados/benchmark.csv`` con una
columna ``version`` (``antes`` / ``despues``). Después, ``analisis_optimizacion.py`` empareja
las réplicas de las dos versiones y corre la prueba pareada.

Uso
---
    # 1) ANTES de optimizar (foto base):
    python -m laboratorio.benchmark_pipeline --version antes --replicas 10

    # 2) DESPUÉS de integrar la optimización:
    python -m laboratorio.benchmark_pipeline --version despues --replicas 10

Regla de oro de la medición (si no, la comparación no vale): las dos versiones se miden en
la MISMA máquina, con las MISMAS réplicas y sin otros programas abiertos. Es el mismo
cuidado de *bloqueo* del experimento factorial de E2.
"""

from __future__ import annotations

import argparse
import contextlib
import gc
import importlib
import io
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
    "commit", "pandas", "pyarrow",
]


def _commit() -> str:
    """Revisión de código que se está midiendo (H3: --version solo es una etiqueta)."""
    import subprocess

    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True,
                              text=True, check=True, cwd=Path(__file__).resolve().parents[1]
                              ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "desconocido"


def _version(paquete: str) -> str:
    from importlib.metadata import PackageNotFoundError, version

    try:
        return version(paquete)
    except PackageNotFoundError:
        return "no instalado"


def _corrida_tiempo(main) -> tuple[float, dict]:
    """Cronometra el pipeline con el rastreador de memoria APAGADO (tiempo limpio)."""
    with TemporaryDirectory(prefix="bench_t_") as tmp:
        gc.collect()
        gc.disable()                     # que el recolector no meta ruido al cronómetro
        inicio = time.perf_counter()
        with contextlib.redirect_stdout(io.StringIO()):   # el pipeline imprime su reporte
            reporte = main(base=tmp)
        segundos = time.perf_counter() - inicio
        gc.enable()
    return segundos, reporte


def _corrida_memoria(main) -> float:
    """Mide la memoria pico con tracemalloc (el tiempo de esta corrida se descarta)."""
    with TemporaryDirectory(prefix="bench_m_") as tmp:
        gc.collect()
        tracemalloc.start()
        tracemalloc.reset_peak()
        with contextlib.redirect_stdout(io.StringIO()):
            main(base=tmp)
        _, pico = tracemalloc.get_traced_memory()
        tracemalloc.stop()
    return pico / 1e6


def correr(version: str, replicas: int, replicas_memoria: int,
           calentamiento: int, maquina: str) -> pd.DataFrame:
    from pipeline import ejecutar
    importlib.reload(ejecutar)           # mide el código que está EN DISCO ahora mismo
    main = ejecutar.main

    print(f"Calentando ({calentamiento} corrida[s] que no se guardan)…", flush=True)
    for _ in range(calentamiento):
        _corrida_tiempo(main)

    filas = []
    for i in range(1, replicas + 1):
        segundos, reporte = _corrida_tiempo(main)
        memoria = _corrida_memoria(main) if i <= replicas_memoria else float("nan")
        cuarentena = int(reporte.get("ventas_en_cuarentena", 0))
        filas.append({
            "version": version,
            "repeticion": i,
            "maquina": maquina,
            "segundos": round(segundos, 4),
            "memoria_pico_mb": round(memoria, 2) if memoria == memoria else float("nan"),
            "filas_plata": int(reporte.get("ventas_en_plata", 0)),
            "filas_cuarentena": cuarentena,
            "errores_validacion": cuarentena,
            "python": platform.python_version(),
            "momento_utc": datetime.now(UTC).isoformat(timespec="seconds"),
            "commit": _commit(), "pandas": _version("pandas"), "pyarrow": _version("pyarrow"),
        })
        mem_txt = f"{memoria:>6.1f} MB" if memoria == memoria else "    —   "
        print(f"  [{version}] réplica {i:>2}/{replicas}: "
              f"{segundos:>6.2f} s · {mem_txt} · cuarentena {cuarentena}", flush=True)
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
    mem = df["memoria_pico_mb"].dropna()
    print(f"\n=== Resumen '{version}' ({len(df)} réplicas) ===")
    print(f"  tiempo : media {df['segundos'].mean():.3f} s  "
          f"(min {df['segundos'].min():.3f}, max {df['segundos'].max():.3f}, "
          f"desv {df['segundos'].std(ddof=1):.3f})")
    if len(mem):
        print(f"  memoria: media {mem.mean():.2f} MB  "
              f"(desv {mem.std(ddof=1):.2f}, n={len(mem)})")
    print(f"  errores: {int(df['filas_cuarentena'].sum())} filas en cuarentena en total")
    print(f"\nGuardado en {CSV}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Benchmark del pipeline AbarrotesPOS (E3).")
    ap.add_argument("--version", required=True,
                    help="etiqueta de la medición: 'antes', 'despues' (o la que compares)")
    ap.add_argument("--replicas", type=int, default=10,
                    help="réplicas cronometradas que sí se guardan (default 10)")
    ap.add_argument("--replicas-memoria", type=int, default=3,
                    help="de esas réplicas, cuántas miden también memoria (default 3)")
    ap.add_argument("--calentamiento", type=int, default=1,
                    help="corridas de calentamiento que NO se guardan (default 1)")
    ap.add_argument("--maquina", default=platform.node() or "desconocida",
                    help="nombre de esta máquina (para no mezclar mediciones)")
    args = ap.parse_args()

    df = correr(args.version, args.replicas, args.replicas_memoria,
                args.calentamiento, args.maquina)
    guardar(df, args.version)
    resumen(df, args.version)


if __name__ == "__main__":
    main()
