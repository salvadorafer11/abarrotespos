"""Carga las ventas reales de una tienda (CSV de su punto de venta o de Excel) a bronce.

    python -m extractores.ventas_cliente ventas.csv    # carga y corre el pipeline
    python -m extractores.ventas_cliente --quitar      # borra las ventas reales y vuelve a la demo

Columnas obligatorias: fecha, producto, piezas, precio_unitario, costo_unitario.
Opcionales (se rellenan si faltan): ticket, hora (12), categoria ("general"),
forma_pago ("contado"), cliente_fiado (""), evento ("").
Plantilla: docs/cliente/plantilla_ventas.csv

Privacidad: si cliente_fiado trae nombres o teléfonos, se cambian por claves F001, F002…
antes de guardar nada. Las ventas reales viven en data/bronce/pos_cliente/ y nunca se suben
al repositorio (.gitignore). El publicador de datos abiertos las rechaza.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
import unicodedata
from pathlib import Path

import pandas as pd

from extractores import bronce, config

OBLIGATORIAS = ["fecha", "producto", "piezas", "precio_unitario", "costo_unitario"]
OPCIONALES = {"hora": 12, "categoria": "general", "forma_pago": "contado",
              "cliente_fiado": "", "evento": ""}
SINONIMOS = {"cantidad": "piezas", "precio": "precio_unitario", "costo": "costo_unitario",
             "pago": "forma_pago", "cliente": "cliente_fiado", "folio": "ticket"}
CARPETA = config.DIR_BRONCE / "pos_cliente"
CLAVE = re.compile(r"^F\d{3,}$")


def _limpio(nombre: str) -> str:
    s = unicodedata.normalize("NFKD", str(nombre)).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]+", "_", s.strip().lower()).strip("_")
    return SINONIMOS.get(s, s)


def leer(ruta: Path) -> pd.DataFrame:
    for codificacion in ("utf-8-sig", "latin-1"):  # Excel en Windows guarda en latin-1
        try:
            return pd.read_csv(ruta, sep=None, engine="python", encoding=codificacion)
        except UnicodeDecodeError:
            continue
    raise SystemExit(f"No pude leer {ruta}: guárdalo desde Excel como 'CSV UTF-8'.")


def preparar(df: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    avisos = []
    df = df.rename(columns=_limpio)
    faltan = [c for c in OBLIGATORIAS if c not in df.columns]
    if faltan:
        raise SystemExit(f"Faltan columnas obligatorias: {', '.join(faltan)}. "
                         "Ve la plantilla docs/cliente/plantilla_ventas.csv")
    for col, valor in OPCIONALES.items():
        if col not in df.columns:
            df[col] = valor
            avisos.append(f"sin columna '{col}': se usó «{valor}»")
    df["fecha"] = pd.to_datetime(df["fecha"], dayfirst=True, errors="coerce")
    sin_fecha = int(df["fecha"].isna().sum())
    if sin_fecha:
        avisos.append(f"{sin_fecha} filas sin fecha válida se descartaron")
        df = df.dropna(subset=["fecha"])
    df["fecha"] = df["fecha"].dt.strftime("%Y-%m-%d")
    if "ticket" not in df.columns:
        df["ticket"] = [f"T{i:07d}" for i in range(1, len(df) + 1)]
    df["ticket"] = df["ticket"].astype(str)
    df["forma_pago"] = df["forma_pago"].astype(str).str.strip().str.lower()
    df[["cliente_fiado", "evento"]] = df[["cliente_fiado", "evento"]].fillna("").astype(str)
    # Cero datos personales: cualquier valor que no sea ya una clave F### se reemplaza.
    nombres = sorted({c for c in df["cliente_fiado"] if c and not CLAVE.match(c)})
    if nombres:
        claves = {n: f"F{i:03d}" for i, n in enumerate(nombres, start=1)}
        df["cliente_fiado"] = df["cliente_fiado"].map(lambda c: claves.get(c, c))
        avisos.append(f"{len(nombres)} clientes de fiado anonimizados como F001…")
    df["fuente"] = "pos_cliente"
    columnas = ["ticket", "fecha", "hora", "producto", "categoria", "piezas",
                "precio_unitario", "costo_unitario", "forma_pago", "cliente_fiado", "evento",
                "fuente"]
    return df[columnas], avisos


def cargar(ruta: Path) -> Path:
    df, avisos = preparar(leer(ruta))
    shutil.rmtree(CARPETA, ignore_errors=True)
    guardado = bronce.guardar("pos_cliente", df.to_csv(index=False).encode("utf-8"),
                              {"descripcion": "ventas reales de la tienda",
                               "archivo_original": ruta.name, "filas": len(df)},
                              subruta="tienda", nombre="ventas", ext="csv")
    print(f"Cargadas {len(df):,} ventas del {df['fecha'].min()} al {df['fecha'].max()} "
          f"en {guardado.relative_to(config.RAIZ)}")
    for a in avisos:
        print("  aviso:", a)
    return guardado


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description="Carga las ventas reales de la tienda.")
    ap.add_argument("archivo", nargs="?", type=Path)
    ap.add_argument("--quitar", action="store_true", help="borrar ventas reales y usar la demo")
    a = ap.parse_args(argv)
    from pipeline import ejecutar

    if a.quitar:
        shutil.rmtree(CARPETA, ignore_errors=True)
        print("Ventas reales borradas: el sistema vuelve a la demo.")
    elif a.archivo:
        cargar(a.archivo)
    else:
        ap.print_help()
        sys.exit(1)
    ejecutar.main()


if __name__ == "__main__":
    main()
