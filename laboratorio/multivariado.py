"""Mapa multivariado de los días de venta (Análisis Estadístico · criterios de E3).

1. Matriz de correlación de 7 variables y normalidad multivariada: Mardia (asimetría y
   curtosis), Henze-Zirkler y gráfica Q-Q de distancias de Mahalanobis.
2. Componentes principales sobre variables estandarizadas: varianza explicada, cargas,
   nombre de cada componente y biplot.
3. MANOVA de dos factores (fin de semana × quincena) sobre tickets, ganancia y venta a fiado:
   Wilks y Pillai, supuestos (Box M) y por qué no basta con tres ANOVA sueltos.

Uso:  python -m laboratorio.multivariado
Salida: laboratorio/resultados/multivariado_*.{csv,json,png}
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy import stats  # noqa: E402
from sklearn.decomposition import PCA  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402
from statsmodels.formula.api import ols  # noqa: E402
from statsmodels.multivariate.manova import MANOVA  # noqa: E402
from statsmodels.stats.anova import anova_lm  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
ORO = RAIZ / "data" / "oro" / "ventas_diarias.csv"
SALIDA = RAIZ / "laboratorio" / "resultados"
VARIABLES = ["tickets", "piezas", "venta", "ganancia", "venta_fiado", "temp_max_c", "lluvia_mm"]
RESPUESTAS = ["tickets", "ganancia", "venta_fiado"]


def dias(ruta: Path = ORO) -> pd.DataFrame:
    d = pd.read_csv(ruta, parse_dates=["fecha"])
    d["evento"] = d["evento"].fillna("")
    d = (d.groupby("fecha", as_index=False)
         .agg(**{c: (c, "sum") for c in ["tickets", "piezas", "venta", "ganancia",
                                          "venta_fiado"]},
              temp_max_c=("temp_max_c", "first"), lluvia_mm=("lluvia_mm", "first"),
              evento=("evento", "first")))
    d["fin_semana"] = np.where(d["fecha"].dt.dayofweek >= 5, "fin de semana", "entre semana")
    d["quincena"] = np.where(d["fecha"].dt.day.isin([15, 16, 30, 31, 1]), "quincena",
                             "normal")
    return d


def mardia(x: np.ndarray) -> dict:
    n, p = x.shape
    c = x - x.mean(0)
    s_inv = np.linalg.inv(np.cov(x, rowvar=False, bias=True))
    d = c @ s_inv @ c.T
    b1 = (d**3).sum() / n**2
    b2 = (np.diag(d) ** 2).mean()
    chi = n * b1 / 6
    gl = p * (p + 1) * (p + 2) / 6
    z = (b2 - p * (p + 2)) / np.sqrt(8 * p * (p + 2) / n)
    return {"asimetria_b1p": float(b1), "chi2": float(chi), "gl": float(gl),
            "p_asimetria": float(stats.chi2.sf(chi, gl)),
            "curtosis_b2p": float(b2), "esperada": float(p * (p + 2)), "z": float(z),
            "p_curtosis": float(2 * stats.norm.sf(abs(z)))}


def henze_zirkler(x: np.ndarray) -> dict:
    """Prueba de Henze-Zirkler (1990), con la aproximación lognormal del estadístico."""
    n, p = x.shape
    c = x - x.mean(0)
    s_inv = np.linalg.pinv(np.cov(x, rowvar=False, bias=True))
    dj = np.einsum("ij,jk,ik->i", c, s_inv, c)
    y = c @ s_inv @ c.T
    djk = dj[:, None] + dj[None, :] - 2 * y
    b = (1 / np.sqrt(2)) * ((n * (2 * p + 1)) / 4) ** (1 / (p + 4))
    b2 = b**2
    hz = n * (np.exp(-b2 / 2 * djk).sum() / n**2
              - 2 * (1 + b2) ** (-p / 2) * np.exp(-b2 / (2 * (1 + b2)) * dj).sum() / n
              + (1 + 2 * b2) ** (-p / 2))
    wb = (1 + b2) * (1 + 3 * b2)
    a = 1 + 2 * b2
    mu = 1 - a ** (-p / 2) * (1 + p * b2 / a + p * (p + 2) * b2**2 / (2 * a**2))
    si2 = (2 * (1 + 4 * b2) ** (-p / 2)
           + 2 * a ** (-p) * (1 + 2 * p * b2**2 / a**2 + 3 * p * (p + 2) * b2**4 / (4 * a**4))
           - 4 * wb ** (-p / 2) * (1 + 3 * p * b2**2 / (2 * wb)
                                   + p * (p + 2) * b2**4 / (2 * wb**2)))
    pmu = np.log(np.sqrt(mu**4 / (si2 + mu**2)))
    psi = np.sqrt(np.log((si2 + mu**2) / mu**2))
    return {"HZ": float(hz), "p": float(stats.lognorm.sf(hz, psi, scale=np.exp(pmu)))}


def box_m(d: pd.DataFrame, grupo: str, cols: list[str]) -> dict:
    grupos = [g[cols].to_numpy() for _, g in d.groupby(grupo)]
    k, p = len(grupos), len(cols)
    ns = np.array([len(g) for g in grupos])
    covs = [np.cov(g, rowvar=False) for g in grupos]
    sp = sum((n - 1) * c for n, c in zip(ns, covs, strict=True)) / (ns.sum() - k)
    m = (ns.sum() - k) * np.log(np.linalg.det(sp)) - sum(
        (n - 1) * np.log(np.linalg.det(c)) for n, c in zip(ns, covs, strict=True))
    c1 = ((2 * p**2 + 3 * p - 1) / (6 * (p + 1) * (k - 1))) * (
        (1 / (ns - 1)).sum() - 1 / (ns.sum() - k))
    chi = m * (1 - c1)
    gl = p * (p + 1) * (k - 1) / 2
    return {"M": float(m), "chi2": float(chi), "gl": float(gl),
            "p": float(stats.chi2.sf(chi, gl))}


def main() -> dict:
    SALIDA.mkdir(parents=True, exist_ok=True)
    d = dias()
    x = d[VARIABLES].to_numpy(float)
    res: dict = {"n_dias": int(len(d)), "variables": VARIABLES, "fuente": "pos_demo (sintética)"}

    # 1) Correlación y normalidad multivariada
    corr = d[VARIABLES].corr()
    corr.round(3).to_csv(SALIDA / "multivariado_correlacion.csv")
    fig, ax = plt.subplots(figsize=(6.5, 5.5))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(VARIABLES)), VARIABLES, rotation=45, ha="right")
    ax.set_yticks(range(len(VARIABLES)), VARIABLES)
    for i in range(len(VARIABLES)):
        for j in range(len(VARIABLES)):
            ax.text(j, i, f"{corr.iat[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im)
    ax.set_title("Correlación entre variables del día")
    fig.tight_layout()
    fig.savefig(SALIDA / "multivariado_correlacion.png", dpi=110)
    plt.close(fig)

    # venta, piezas y ganancia son casi colineales: para la normalidad se usan variables
    # con matriz de covarianza bien condicionada (se reporta el número de condición).
    norm_vars = ["tickets", "ganancia", "venta_fiado", "temp_max_c", "lluvia_mm"]
    xn = d[norm_vars].to_numpy(float)
    res["normalidad"] = {"variables": norm_vars,
                         "condicion_cov_7vars": float(np.linalg.cond(np.cov(x, rowvar=False))),
                         "mardia": mardia(xn), "henze_zirkler": henze_zirkler(xn)}
    sin_lluvia = ["tickets", "ganancia", "venta_fiado", "temp_max_c"]
    res["normalidad"]["sin_lluvia"] = {
        "variables": sin_lluvia, "mardia": mardia(d[sin_lluvia].to_numpy(float)),
        "henze_zirkler": henze_zirkler(d[sin_lluvia].to_numpy(float))}
    c = xn - xn.mean(0)
    dm = np.einsum("ij,jk,ik->i", c, np.linalg.inv(np.cov(xn, rowvar=False)), c)
    teo = stats.chi2.ppf((np.arange(1, len(dm) + 1) - 0.5) / len(dm), df=len(norm_vars))
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.scatter(teo, np.sort(dm), s=8, alpha=0.6)
    lim = max(teo.max(), dm.max())
    ax.plot([0, lim], [0, lim], color="red", lw=1)
    ax.set_xlabel(f"Cuantil teórico χ² ({len(norm_vars)} gl)")
    ax.set_ylabel("Distancia de Mahalanobis² ordenada")
    ax.set_title("Q-Q de Mahalanobis")
    fig.tight_layout()
    fig.savefig(SALIDA / "multivariado_qq_mahalanobis.png", dpi=110)
    plt.close(fig)
    res["normalidad"]["pct_dias_fuera_chi2_975"] = float(
        (dm > stats.chi2.ppf(0.975, len(norm_vars))).mean() * 100)

    # 2) Componentes principales (estandarizadas)
    z = StandardScaler().fit_transform(x)
    pca = PCA().fit(z)
    var = pca.explained_variance_ratio_
    cargas = pd.DataFrame(pca.components_.T, index=VARIABLES,
                          columns=[f"CP{i + 1}" for i in range(len(VARIABLES))])
    cargas.round(3).to_csv(SALIDA / "multivariado_pca_cargas.csv")
    nombres = {}
    for cp in ["CP1", "CP2", "CP3"]:
        top = cargas[cp].abs().sort_values(ascending=False).index[:3].tolist()
        nombres[cp] = top
    res["pca"] = {"varianza_explicada_%": [round(float(v) * 100, 2) for v in var],
                  "acumulada_%": [round(float(v) * 100, 2) for v in np.cumsum(var)],
                  "eigenvalores": [round(float(v), 3) for v in pca.explained_variance_],
                  "componentes_kaiser": int((pca.explained_variance_ > 1).sum()),
                  "variables_que_mas_pesan": nombres,
                  "cargas": cargas.iloc[:, :3].round(3).to_dict()}
    puntaje = pca.transform(z)
    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    ax[0].bar(range(1, len(var) + 1), var * 100)
    ax[0].plot(range(1, len(var) + 1), np.cumsum(var) * 100, "o-", color="black")
    ax[0].set_xlabel("Componente")
    ax[0].set_ylabel("% de varianza")
    ax[0].set_title("Varianza explicada (barras) y acumulada")
    colores = {"entre semana": "#4C78A8", "fin de semana": "#F58518"}
    for g, sub in d.groupby("fin_semana"):
        ax[1].scatter(puntaje[sub.index, 0], puntaje[sub.index, 1], s=9, alpha=0.5,
                      color=colores[g], label=g)
    esc = np.abs(puntaje[:, :2]).max() * 0.9
    for v in VARIABLES:
        ax[1].arrow(0, 0, cargas.loc[v, "CP1"] * esc, cargas.loc[v, "CP2"] * esc,
                    color="black", head_width=0.08, length_includes_head=True)
        if v in ("piezas", "venta", "ganancia"):
            continue  # misma dirección que tickets: una sola etiqueta para las cuatro
        etiqueta = "tickets · piezas · venta · ganancia" if v == "tickets" else v
        ax[1].text(cargas.loc[v, "CP1"] * esc * 1.04, cargas.loc[v, "CP2"] * esc * 1.08 - 0.6,
                   etiqueta, fontsize=8, ha="right" if v == "tickets" else "left")
    ax[1].set_xlabel(f"CP1 · volumen de venta ({var[0] * 100:.1f} %)")
    ax[1].set_ylabel(f"CP2 · clima ({var[1] * 100:.1f} %)")
    ax[1].set_title("Biplot: cada punto es un día")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(SALIDA / "multivariado_pca_biplot.png", dpi=110)
    plt.close(fig)

    # 3) MANOVA (días sin evento especial, para aislar fin de semana y quincena)
    m = d[d["evento"] == ""].copy()
    res["manova"] = {"respuestas": RESPUESTAS, "factores": ["fin_semana", "quincena"],
                     "n_dias": int(len(m)),
                     "medias": m.groupby(["fin_semana", "quincena"])[RESPUESTAS].mean()
                     .round(1).reset_index().to_dict("records")}
    mv = MANOVA.from_formula(f"{' + '.join(RESPUESTAS)} ~ fin_semana * quincena", data=m)
    pruebas = mv.mv_test()
    filas = []
    for efecto in ["fin_semana", "quincena", "fin_semana:quincena"]:
        t = pruebas.results[efecto]["stat"]
        for prueba in ["Wilks' lambda", "Pillai's trace"]:
            r = t.loc[prueba]
            filas.append({"efecto": efecto, "prueba": prueba, "valor": float(r["Value"]),
                          "F": float(r["F Value"]), "p": float(r["Pr > F"])})
    pd.DataFrame(filas).to_csv(SALIDA / "multivariado_manova.csv", index=False)
    res["manova"]["pruebas"] = filas
    m["celda"] = m["fin_semana"] + " / " + m["quincena"]
    res["manova"]["box_m"] = box_m(m, "celda", RESPUESTAS)
    anovas = {}
    for y in RESPUESTAS:
        a = anova_lm(ols(f"{y} ~ fin_semana * quincena", data=m).fit(), typ=2)
        anovas[y] = {k: float(a.loc[k, "PR(>F)"]) for k in a.index if k != "Residual"}
    res["manova"]["anovas_por_separado_p"] = anovas
    res["manova"]["correlacion_respuestas"] = m[RESPUESTAS].corr().round(3).to_dict()

    (SALIDA / "multivariado.json").write_text(json.dumps(res, indent=2, ensure_ascii=False),
                                              encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("normalidad", "pca")}, indent=1,
                     ensure_ascii=False)[:3500])
    print(pd.DataFrame(filas).round(4).to_string())
    print("Box M", res["manova"]["box_m"])
    print("ANOVAs", json.dumps(anovas, indent=1))
    return res


if __name__ == "__main__":
    main()
