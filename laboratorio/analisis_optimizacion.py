"""Análisis de la optimización — E3, Análisis Estadístico (tareas A3 y A4).

Lee ``laboratorio/resultados/benchmark.csv`` (lo que deja ``benchmark_pipeline.py``),
empareja las réplicas de dos versiones (por defecto ``antes`` vs ``despues``) y, para
tiempo y memoria, calcula:

  1. la normalidad de las diferencias (Shapiro-Wilk),
  2. la prueba pareada adecuada: **t pareada** si las diferencias son normales,
     **Wilcoxon** si no lo son,
  3. el **intervalo de confianza al 95 %** de la diferencia media,
  4. el **% de mejora** y el tamaño del efecto (d de Cohen pareada).

Produce:
  * ``resultados/comparativa_E3.png``  — gráfica de barras antes/después con barras de error,
  * ``resultados/resumen_optimizacion.json`` — todos los números, para citarlos en los docs.

Uso
---
    python -m laboratorio.analisis_optimizacion
    python -m laboratorio.analisis_optimizacion --a antes --b despues
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

RESULTADOS = Path(__file__).resolve().parent / "resultados"
CSV = RESULTADOS / "benchmark.csv"
JSON_OUT = RESULTADOS / "resumen_optimizacion.json"
PNG_OUT = RESULTADOS / "comparativa_E3.png"

METRICAS = {
    "segundos": ("Tiempo de ejecución", "s"),
    "memoria_pico_mb": ("Memoria pico", "MB"),
}


def _emparejar(df: pd.DataFrame, a: str, b: str, metrica: str):
    """Regresa dos arreglos alineados por número de réplica (medición pareada).

    La memoria solo se mide en las primeras réplicas (ver benchmark_pipeline), así que
    se descartan los vacíos antes de emparejar: cada métrica usa las réplicas que sí tiene.
    """
    da = df[df["version"] == a].set_index("repeticion")[metrica].dropna()
    db = df[df["version"] == b].set_index("repeticion")[metrica].dropna()
    comun = da.index.intersection(db.index)
    return da.loc[comun].to_numpy(float), db.loc[comun].to_numpy(float), len(comun)


def analizar_metrica(antes: np.ndarray, despues: np.ndarray, metrica: str) -> dict:
    n = len(antes)
    dif = antes - despues                      # positivo = mejoró (bajó el valor)
    media_a, media_b = antes.mean(), despues.mean()
    mejora_pct = (media_a - media_b) / media_a * 100 if media_a else 0.0

    # 1) ¿las diferencias son normales? (decide qué prueba usar)
    if n >= 3 and np.ptp(dif) > 0:
        _, p_norm = stats.shapiro(dif)
        normal = p_norm > 0.05
    else:
        p_norm, normal = float("nan"), False

    # 2) prueba pareada adecuada
    #    Ojo con el caso determinista: si TODAS las diferencias son iguales, no hay varianza
    #    y una prueba de hipótesis no aplica. Hay que separar dos situaciones distintas que
    #    se ven iguales para Wilcoxon: que la diferencia sea siempre 0 (no cambió nada) o
    #    que sea siempre la misma cantidad distinta de 0 (cambió, y de forma exacta).
    if np.allclose(dif, 0):
        prueba = "sin diferencia (todas las réplicas iguales)"
        stat, p = float("nan"), 1.0
    elif np.ptp(dif) == 0:
        prueba = "medición determinista (diferencia constante, sin varianza)"
        stat, p = float("nan"), 0.0
    elif normal:
        prueba = "t pareada"
        stat, p = stats.ttest_rel(antes, despues)
    else:
        prueba = "Wilcoxon (rangos con signo)"
        stat, p = stats.wilcoxon(antes, despues)

    # 3) IC 95 % de la diferencia media (t de Student)
    sd = dif.std(ddof=1) if n > 1 else 0.0
    if n > 1 and sd > 0:
        t_crit = stats.t.ppf(0.975, n - 1)
        margen = t_crit * sd / np.sqrt(n)
    else:
        margen = 0.0
    ic = (dif.mean() - margen, dif.mean() + margen)

    # 4) tamaño del efecto (d de Cohen pareada).
    #    Si no hay varianza en las diferencias, la d no está definida (se dividiría entre 0):
    #    se reporta como None en vez de inventar un 0, que se leería como "sin efecto".
    d_cohen = dif.mean() / sd if sd > 0 else None

    return {
        "n_replicas": n,
        "media_antes": round(float(media_a), 3),
        "media_despues": round(float(media_b), 3),
        "desv_antes": round(float(antes.std(ddof=1)), 3) if n > 1 else 0.0,
        "desv_despues": round(float(despues.std(ddof=1)), 3) if n > 1 else 0.0,
        "diferencia_media": round(float(dif.mean()), 3),
        "mejora_pct": round(float(mejora_pct), 1),
        "normalidad_shapiro_p": None if np.isnan(p_norm) else round(float(p_norm), 4),
        "prueba": prueba,
        "estadistico": None if np.isnan(stat) else round(float(stat), 4),
        "p_valor": round(float(p), 6),
        "significativo_95": bool(p < 0.05),
        "ic95_diferencia": [round(float(ic[0]), 3), round(float(ic[1]), 3)],
        "d_cohen": None if d_cohen is None else round(float(d_cohen), 2),
    }


def grafica(df: pd.DataFrame, a: str, b: str, res: dict) -> None:
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib no está instalado; me salto la gráfica)")
        return

    fig, ejes = plt.subplots(1, len(METRICAS), figsize=(9, 4))
    verde, gris = "#0d7a6b", "#9aa8a5"
    for ax, (metrica, (titulo, unidad)) in zip(ejes, METRICAS.items(), strict=True):
        r = res["metricas"][metrica]
        valores = [r["media_antes"], r["media_despues"]]
        errores = [r["desv_antes"], r["desv_despues"]]
        barras = ax.bar([a, b], valores, yerr=errores, capsize=6,
                        color=[gris, verde], width=0.6)
        ax.bar_label(barras, fmt="%.1f", padding=3, fontsize=10)
        ax.set_title(f"{titulo}  ({unidad})", fontsize=11)
        ax.set_ylabel(unidad)
        pct = r["mejora_pct"]
        pie = f"−{pct:.1f}%" if pct >= 0 else f"+{abs(pct):.1f}%"
        sig = "significativo" if r["significativo_95"] else "no significativo"
        ax.text(0.5, -0.18, f"{pie} · {sig} (p={r['p_valor']:.3g})",
                ha="center", transform=ax.transAxes, fontsize=9, color="#51625f")
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Optimización del pipeline — antes vs después", fontsize=13, weight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.96))
    fig.savefig(PNG_OUT, dpi=130)
    print(f"  Gráfica → {PNG_OUT}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Prueba pareada antes/después del pipeline.")
    ap.add_argument("--a", default="antes", help="versión base (default 'antes')")
    ap.add_argument("--b", default="despues", help="versión optimizada (default 'despues')")
    args = ap.parse_args()

    if not CSV.exists():
        raise SystemExit(f"No existe {CSV}. Corre primero el benchmark (--version antes).")
    df = pd.read_csv(CSV)
    versiones = set(df["version"])
    faltan = {args.a, args.b} - versiones
    if faltan:
        print(f"Todavía falta medir: {', '.join(sorted(faltan))}.")
        print(f"Versiones que ya hay: {', '.join(sorted(versiones))}.")
        print("Cuando Julio integre su optimización, corre:")
        print("  python -m laboratorio.benchmark_pipeline --version despues --replicas 12")
        print("  python -m laboratorio.analisis_optimizacion")
        raise SystemExit(0)

    res = {"base": args.a, "optimizada": args.b, "metricas": {}}
    print(f"\nComparando '{args.a}'  vs  '{args.b}':\n")
    for metrica, (titulo, unidad) in METRICAS.items():
        antes, despues, n = _emparejar(df, args.a, args.b, metrica)
        r = analizar_metrica(antes, despues, metrica)
        res["metricas"][metrica] = r
        pct = r["mejora_pct"]
        flecha = "▼ mejoró" if pct > 0 else ("▲ empeoró" if pct < 0 else "= igual")
        sig = "significativo" if r["significativo_95"] else "NO significativo"
        ic = r["ic95_diferencia"]
        print(f"{titulo} ({unidad}):")
        print(f"  {args.a} {r['media_antes']}±{r['desv_antes']}  →  "
              f"{args.b} {r['media_despues']}±{r['desv_despues']}   {flecha} {pct:+.1f}%")
        print(f"  {r['prueba']}: p = {r['p_valor']:.4g}  ({sig} al 95%)")
        print(f"  IC 95% de la diferencia: [{ic[0]}, {ic[1]}] {unidad}")
        d = r["d_cohen"]
        print(f"  tamaño del efecto (d de Cohen): "
              f"{d if d is not None else 'no aplica (sin varianza)'}\n")

    # eje de errores (filas en cuarentena): se reporta aunque la demo sea limpia
    err_a = int(df[df["version"] == args.a]["filas_cuarentena"].sum())
    err_b = int(df[df["version"] == args.b]["filas_cuarentena"].sum())
    res["errores"] = {"cuarentena_total_antes": err_a, "cuarentena_total_despues": err_b}

    JSON_OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Resumen → {JSON_OUT}")
    grafica(df, args.a, args.b, res)


if __name__ == "__main__":
    main()
