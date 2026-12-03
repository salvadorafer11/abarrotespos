"""Exporta lo que la app de la tienda muestra sin internet (pwa/datos.json).

Lee solo la capa oro y los resultados del laboratorio; no toca ventas reales.

    python pwa/exportar.py
"""
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ORO = RAIZ / "data" / "oro"
LAB = RAIZ / "laboratorio" / "resultados"
SALIDA = Path(__file__).resolve().parent / "datos.json"
DIAS = {"Monday": "lunes", "Tuesday": "martes", "Wednesday": "miércoles", "Thursday": "jueves",
        "Friday": "viernes", "Saturday": "sábado", "Sunday": "domingo"}


def _r(x, n=0):
    return None if pd.isna(x) else round(float(x), n)


def _texto(x) -> str:
    return x if isinstance(x, str) else ""


def _resumen(d: pd.DataFrame) -> dict:
    return {"venta": _r(d["venta"].sum()), "ganancia": _r(d["ganancia"].sum()),
            "tickets": int(d["tickets"].sum()), "dias": int(len(d)),
            "venta_dia": _r(d["venta"].mean()), "fiado": _r(d["venta_fiado"].sum())}


def _error_pronostico() -> float | None:
    """MAPE del modelo elegido: menor RMSE entre los que dejan residuos de ruido blanco."""
    ruta = LAB / "pronostico_metricas.csv"
    if not ruta.exists():
        return None
    met = pd.read_csv(ruta)
    if not {"MAPE_%", "RMSE", "residuos_ruido_blanco"} <= set(met.columns):
        return None
    limpios = met[met["residuos_ruido_blanco"].astype(str) == "True"]
    return _r(limpios.sort_values("RMSE").iloc[0]["MAPE_%"], 1) if len(limpios) else None


def exportar() -> dict:
    vd = pd.read_csv(ORO / "ventas_diarias.csv", parse_dates=["fecha"]).sort_values("fecha")
    ultimo = vd["fecha"].max()
    hace30, hace60 = ultimo - pd.Timedelta(days=30), ultimo - pd.Timedelta(days=60)
    actual = vd[vd["fecha"] > hace30]
    anterior = vd[(vd["fecha"] <= hace30) & (vd["fecha"] > hace60)]

    pr = pd.read_csv(LAB / "pronostico_14dias.csv", parse_dates=["fecha"])
    pm = pd.read_csv(ORO / "ventas_producto_mes.csv")
    meses = sorted(pm["mes"].unique())
    mes = meses[-2] if len(meses) > 1 else meses[-1]          # último mes completo
    top = pm[pm["mes"] == mes].sort_values("ganancia", ascending=False)
    cp = pd.read_csv(ORO / "comparativo_precios.csv")
    ds = pd.read_csv(ORO / "ventas_por_dia_semana.csv")
    ds["orden"] = ds["dia_semana"].map({d: i for i, d in enumerate(DIAS)}).fillna(9)
    ev = pd.read_csv(ORO / "ventas_por_evento.csv")

    datos = {
        "generado": datetime.now(UTC).isoformat(timespec="seconds"),
        "fuente": sorted(vd["fuente"].unique().tolist()),
        "es_demo": bool((vd["fuente"] == "pos_demo").all()),
        "ultimo_dia": ultimo.strftime("%Y-%m-%d"),
        "resumen": {"actual": _resumen(actual), "anterior": _resumen(anterior)},
        "ventas_dias": [{"f": r.fecha.strftime("%Y-%m-%d"), "v": _r(r.venta),
                         "g": _r(r.ganancia, 1), "e": _texto(r.evento)}
                        for r in vd.tail(56).itertuples(index=False)],
        "pronostico": [{"f": r.fecha.strftime("%Y-%m-%d"), "v": _r(r.venta_esperada),
                        "min": _r(r.minimo_95), "max": _r(r.maximo_95)}
                       for r in pr.itertuples(index=False)],
        "mes_productos": mes,
        "productos": [{"p": r.producto, "c": r.categoria, "pz": int(r.piezas),
                       "v": _r(r.venta), "g": _r(r.ganancia)}
                      for r in top.itertuples(index=False)],
        "precios": [{"p": r.producto, "c": r.categoria, "tu": _r(r.tu_precio, 2),
                     "costo": _r(r.tu_costo, 2), "med": _r(r.mercado_mediana, 2),
                     "min": _r(r.mercado_min, 2), "donde": _texto(r.mejor_cadena)}
                    for r in cp.itertuples(index=False)],
        "dias_semana": [{"d": DIAS.get(r.dia_semana, r.dia_semana), "v": _r(r.venta_promedio)}
                        for r in ds.sort_values("orden").itertuples(index=False)],
        "eventos": [{"e": _texto(r.evento).replace("_", " ").capitalize() or "Día normal",
                     "v": _r(r.venta_promedio_dia), "dias": int(r.dias)}
                    for r in ev.itertuples(index=False)],
        "error_pronostico": _error_pronostico(),
    }
    texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
    SALIDA.write_text(texto, encoding="utf-8")
    return datos


if __name__ == "__main__":
    d = exportar()
    print(f"pwa/datos.json: {len(d['precios'])} productos, {len(d['pronostico'])} días de "
          f"pronóstico, último día {d['ultimo_dia']}, demo={d['es_demo']}, "
          f"MAPE={d['error_pronostico']}")
