"""Pronóstico de la venta diaria de la tienda (Análisis Estadístico · criterios de E1).

Qué hace, en el orden de la rúbrica:
1. Caracteriza la serie y la descompone (aditiva vs. multiplicativa, con la razón medida).
2. Estacionariedad (Dickey-Fuller aumentada) y autocorrelación (ACF y PACF).
3. Ajusta cuatro modelos: suavizamiento simple, Holt, Holt-Winters y SARIMA.
4. Los compara con datos de prueba (los últimos 28 días) con MAE, RMSE y MAPE.
5. Revisa los residuos del ganador (Ljung-Box) y pronostica 14 días con intervalo del 95 %.

Uso:  python -m laboratorio.pronostico
Salida: laboratorio/resultados/pronostico_*.{csv,json,png}
"""

from __future__ import annotations

import json
import warnings
from itertools import product
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf  # noqa: E402
from statsmodels.stats.diagnostic import acorr_ljungbox  # noqa: E402
from statsmodels.tsa.holtwinters import ExponentialSmoothing, Holt, SimpleExpSmoothing  # noqa: E402
from statsmodels.tsa.seasonal import seasonal_decompose  # noqa: E402
from statsmodels.tsa.statespace.sarimax import SARIMAX  # noqa: E402
from statsmodels.tsa.stattools import adfuller  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ORO = RAIZ / "data" / "oro" / "ventas_diarias.csv"
SALIDA = RAIZ / "laboratorio" / "resultados"
PRUEBA = 28      # días que se apartan para calificar los modelos
HORIZONTE = 14   # días a pronosticar
PERIODO = 7      # la semana manda: el fin de semana vende más

warnings.filterwarnings("ignore")


def serie_diaria(ruta: Path = ORO) -> pd.Series:
    d = pd.read_csv(ruta, parse_dates=["fecha"])
    s = d.groupby("fecha")["venta"].sum().asfreq("D")
    return s.interpolate()  # no hay huecos con la demo; con ventas reales cubre un día sin captura


def calendario(indice: pd.DatetimeIndex) -> pd.DataFrame:
    """Variables que se conocen por adelantado: quincena y eventos del calendario local."""
    d = pd.DataFrame(index=indice)
    d["quincena"] = indice.day.isin([15, 16, 30, 31, 1]).astype(float)
    d["cabalgata"] = ((indice.month == 2) & (indice.day == 2)).astype(float)
    d["fiestas"] = ((indice.month == 2) & (indice.day <= 14)).astype(float) - d["cabalgata"]
    d["navidad"] = ((indice.month == 12) & (indice.day >= 20)).astype(float)
    return d


def calendario_semana(indice: pd.DatetimeIndex) -> pd.DataFrame:
    """Calendario más el día de la semana (lunes es la base)."""
    d = calendario(indice)
    for k, nombre in enumerate(["mar", "mie", "jue", "vie", "sab", "dom"], start=1):
        d[nombre] = (indice.dayofweek == k).astype(float)
    return d


def ljung(resid, arranque: int = 2 * PERIODO) -> dict:
    """Ljung-Box sin los primeros residuos, que con modelos diferenciados son de arranque."""
    r = pd.Series(np.asarray(resid)).iloc[arranque:].dropna()
    lb = acorr_ljungbox(r, lags=[PERIODO, 2 * PERIODO], return_df=True)
    return {f"lag_{int(k)}": {"Q": float(x.lb_stat), "p": float(x.lb_pvalue)}
            for k, x in lb.iterrows()}


def metricas(real: pd.Series, pred: pd.Series) -> dict:
    e = real.values - pred.values
    return {"MAE": float(np.mean(np.abs(e))), "RMSE": float(np.sqrt(np.mean(e**2))),
            "MAPE_%": float(np.mean(np.abs(e / real.values)) * 100)}


def tipo_estacionalidad(s: pd.Series) -> dict:
    """Aditiva si la amplitud semanal no crece con el nivel; multiplicativa si crece."""
    sem = s.resample("W").agg(["mean", "std"]).dropna()
    r = float(np.corrcoef(sem["mean"], sem["std"])[0, 1])
    add = seasonal_decompose(s, model="additive", period=PERIODO)
    mul = seasonal_decompose(s, model="multiplicative", period=PERIODO)
    # residuo relativo: qué tan bien explica cada forma la serie
    rel_add = float(np.nanstd(add.resid) / s.mean())
    rel_mul = float(np.nanstd(mul.resid - 1))
    elegido = "multiplicative" if (r > 0.3 or rel_mul < rel_add) else "additive"
    return {"corr_nivel_amplitud": r, "resid_rel_aditivo": rel_add,
            "resid_rel_multiplicativo": rel_mul, "modelo": elegido}


def mejor_sarima(train: pd.Series) -> tuple[tuple, tuple, float]:
    mejor = (None, None, np.inf)
    # 18 combinaciones: la parte estacional se fija en (1,0,1)7 porque la ACF muestra picos
    # en los rezagos 7, 14, 21 que decaen despacio (un AR y un MA estacional los cubren).
    for p, d, q in product(range(3), (0, 1), range(3)):
        sp, sq = 1, 1
        try:
            m = SARIMAX(train, order=(p, d, q), seasonal_order=(sp, 0, sq, PERIODO),
                        trend="c" if d == 0 else "n").fit(disp=False)
        except Exception:  # noqa: BLE001 - combinación que no converge: se salta
            continue
        if m.aic < mejor[2]:
            mejor = ((p, d, q), (sp, 0, sq, PERIODO), float(m.aic))
    return mejor


def main() -> dict:
    SALIDA.mkdir(parents=True, exist_ok=True)
    s = serie_diaria()
    train, test = s.iloc[:-PRUEBA], s.iloc[-PRUEBA:]
    res: dict = {"n_dias": int(len(s)), "desde": str(s.index.min().date()),
                 "hasta": str(s.index.max().date()), "dias_prueba": PRUEBA,
                 "venta_promedio_dia": float(s.mean()), "fuente": "pos_demo (sintética)"}

    # 1) Caracterización y descomposición
    est = tipo_estacionalidad(s)
    res["descomposicion"] = est
    dec = seasonal_decompose(s, model=est["modelo"], period=PERIODO)
    fig = dec.plot()
    fig.set_size_inches(10, 7)
    fig.suptitle(f"Descomposición {est['modelo']} (periodo semanal)", y=1.01)
    fig.savefig(SALIDA / "pronostico_descomposicion.png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    efecto = dec.seasonal.groupby(dec.seasonal.index.dayofweek).mean()
    res["factor_estacional_dia"] = {d: round(float(v), 4) for d, v in zip(
        ["lun", "mar", "mie", "jue", "vie", "sab", "dom"], efecto, strict=True)}

    # 2) Estacionariedad y autocorrelación
    adf_nivel = adfuller(s, autolag="AIC")
    adf_dif = adfuller(s.diff(PERIODO).dropna(), autolag="AIC")
    res["dickey_fuller"] = {
        "nivel": {"estadistico": float(adf_nivel[0]), "p": float(adf_nivel[1])},
        "diferencia_estacional": {"estadistico": float(adf_dif[0]), "p": float(adf_dif[1])}}
    fig, ax = plt.subplots(1, 2, figsize=(11, 3.6))
    plot_acf(s, lags=35, ax=ax[0])
    plot_pacf(s, lags=35, ax=ax[1], method="ywm")
    ax[0].set_title("ACF de la venta diaria")
    ax[1].set_title("PACF de la venta diaria")
    fig.tight_layout()
    fig.savefig(SALIDA / "pronostico_acf_pacf.png", dpi=110)
    plt.close(fig)

    # 3) Cuatro modelos
    modelos = {}
    ses = SimpleExpSmoothing(train, initialization_method="estimated").fit()
    modelos["Suavizamiento simple"] = (ses, {"alpha": ses.params["smoothing_level"]})
    holt = Holt(train, damped_trend=True, initialization_method="estimated").fit()
    modelos["Holt (tendencia amortiguada)"] = (holt, {
        "alpha": holt.params["smoothing_level"], "beta": holt.params["smoothing_trend"],
        "phi": holt.params["damping_trend"]})
    hw = ExponentialSmoothing(train, trend="add", damped_trend=True,
                              seasonal="mul" if est["modelo"] == "multiplicative" else "add",
                              seasonal_periods=PERIODO,
                              initialization_method="estimated").fit()
    modelos["Holt-Winters"] = (hw, {
        "alpha": hw.params["smoothing_level"], "beta": hw.params["smoothing_trend"],
        "gamma": hw.params["smoothing_seasonal"], "phi": hw.params["damping_trend"],
        "estacionalidad": "multiplicativa" if est["modelo"] == "multiplicative" else "aditiva"})
    orden, orden_est, aic = mejor_sarima(train)
    sar = SARIMAX(train, order=orden, seasonal_order=orden_est,
                  trend="c" if orden[1] == 0 else "n").fit(disp=False)
    modelos["SARIMA"] = (sar, {"orden": list(orden), "orden_estacional": list(orden_est),
                               "AIC": aic})
    exo_tr, exo_te = calendario(train.index), calendario(test.index)
    sarx = SARIMAX(train, exog=exo_tr, order=orden, seasonal_order=orden_est,
                   trend="c" if orden[1] == 0 else "n").fit(disp=False)
    modelos["SARIMAX (SARIMA + quincena y eventos)"] = (sarx, {
        "orden": list(orden), "orden_estacional": list(orden_est), "AIC": float(sarx.aic),
        "efecto_quincena_$": float(sarx.params["quincena"])})
    reg = SARIMAX(train, exog=calendario_semana(train.index), order=(0, 0, 0),
                  trend="c").fit(disp=False)
    modelos["Regresión con calendario (ARIMAX 0,0,0)"] = (reg, {
        "efectos_$": {k: round(float(v), 1) for k, v in reg.params.items()
                      if k not in ("sigma2",)}})

    # 4) Comparación en datos de prueba
    filas, preds = [], {}
    for nombre, (m, params) in modelos.items():
        if nombre.startswith("SARIMAX"):
            f = m.forecast(PRUEBA, exog=exo_te)
        elif nombre.startswith("Regresión"):
            f = m.forecast(PRUEBA, exog=calendario_semana(test.index))
        else:
            f = m.forecast(PRUEBA)
        p = pd.Series(np.asarray(f), index=test.index)
        preds[nombre] = p
        lb_m = ljung(m.resid)
        filas.append({"modelo": nombre, **metricas(test, p),
                      "ljung_box_p_lag14": lb_m[f"lag_{2 * PERIODO}"]["p"],
                      "residuos_ruido_blanco": lb_m[f"lag_{2 * PERIODO}"]["p"] > 0.05,
                      "parametros": json.dumps({k: (round(v, 4) if isinstance(v, float) else v)
                                                for k, v in params.items()})})
    tabla = pd.DataFrame(filas).sort_values("RMSE").reset_index(drop=True)
    tabla.to_csv(SALIDA / "pronostico_metricas.csv", index=False)
    # Gana el de menor RMSE entre los que dejan residuos de ruido blanco: un modelo con
    # patrón sin explicar en sus errores da intervalos que no se pueden creer.
    validos = tabla[tabla["residuos_ruido_blanco"]]
    ganador = (validos if len(validos) else tabla).iloc[0]["modelo"]
    res["comparacion"] = tabla.drop(columns="parametros").round(4).to_dict("records")
    res["parametros"] = {n: json.loads(p) for n, p in zip(tabla.modelo, tabla.parametros,
                                                          strict=True)}
    res["ganador"] = ganador

    fig, ax = plt.subplots(figsize=(11, 4))
    s.iloc[-90:].plot(ax=ax, color="black", lw=1.4, label="Real")
    for nombre, p in preds.items():
        p.plot(ax=ax, lw=2 if nombre == ganador else 1,
               ls="-" if nombre == ganador else "--", label=nombre)
    ax.axvline(test.index[0], color="gray", ls=":")
    ax.set_title(f"Últimos 90 días y pronóstico de prueba (ganador: {ganador})")
    ax.set_ylabel("Venta del día ($)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(SALIDA / "pronostico_comparacion.png", dpi=110)
    plt.close(fig)

    # 5) Residuos del ganador y pronóstico final con toda la serie
    m_gan = modelos[ganador][0]
    res["ljung_box"] = ljung(m_gan.resid)

    if ganador.startswith(("SARIMA", "Regresión")):
        exo_f = {"SARIMAX": calendario, "Regresión": calendario_semana}.get(
            ganador.split(" ")[0])
        futuro = pd.date_range(s.index[-1] + pd.Timedelta(days=1), periods=HORIZONTE, freq="D")
        # Mismos parámetros del ganador; solo se le agregan los días de prueba al estado.
        final = m_gan.append(test, exog=exo_f(test.index) if exo_f else None)
        fc = final.get_forecast(HORIZONTE, exog=exo_f(futuro) if exo_f else None)
        media, ic = fc.predicted_mean, fc.conf_int(alpha=0.05)
        bajo, alto = ic.iloc[:, 0], ic.iloc[:, 1]
    else:
        tipo = {"Holt-Winters": dict(trend="add", damped_trend=True,
                                     seasonal="mul" if est["modelo"] == "multiplicative"
                                     else "add", seasonal_periods=PERIODO),
                "Holt (tendencia amortiguada)": dict(trend="add", damped_trend=True),
                "Suavizamiento simple": {}}[ganador]
        final = ExponentialSmoothing(s, initialization_method="estimated", **tipo).fit()
        media = final.forecast(HORIZONTE)
        sim = final.simulate(HORIZONTE, repetitions=2000, error="mul"
                             if est["modelo"] == "multiplicative" else "add",
                             random_state=42)
        bajo, alto = sim.quantile(0.025, axis=1), sim.quantile(0.975, axis=1)
    fc = pd.DataFrame({"fecha": media.index.date, "venta_esperada": media.values.round(2),
                       "minimo_95": np.asarray(bajo).round(2),
                       "maximo_95": np.asarray(alto).round(2)})
    fc.to_csv(SALIDA / "pronostico_14dias.csv", index=False)
    res["pronostico"] = {"total_14_dias": float(fc.venta_esperada.sum()),
                         "ancho_medio_intervalo": float((fc.maximo_95 - fc.minimo_95).mean())}

    (SALIDA / "pronostico.json").write_text(json.dumps(res, indent=2, ensure_ascii=False),
                                            encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("descomposicion", "dickey_fuller", "comparacion",
                                          "ganador", "ljung_box", "pronostico")},
                     indent=2, ensure_ascii=False))
    return res


if __name__ == "__main__":
    main()
