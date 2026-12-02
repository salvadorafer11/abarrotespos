"""Demo en vivo del Demo Day: "cerrar la caja del día".

Simula que la tienda cierra su día: llega un lote nuevo de tickets (con tres tickets malos a
propósito), entra a bronce con su SHA-256, pasa la puerta de calidad (los malos se van a
cuarentena con su motivo) y la capa oro se actualiza. Después se recarga el tablero y aparece
el día nuevo.

    python -m demo.caja_del_dia             # cierra la caja del día siguiente al último
    python -m demo.caja_del_dia --deshacer  # borra la captura de la demo y regenera todo

La captura de la demo vive en data/bronce/pos_demo/en_vivo/ y no se sube al repositorio.
"""

from __future__ import annotations

import argparse
import gzip
import io
import shutil
import time

import pandas as pd

from extractores import bronce, config
from pipeline import ejecutar, ventas_demo

EN_VIVO = config.DIR_BRONCE / "pos_demo" / "en_vivo"
BASE = config.DIR_BRONCE / "pos_demo" / "demo" / "tickets_demo.csv.gz"

# Tres errores típicos de un punto de venta real: dedazo en piezas, venta registrada de
# madrugada (reloj mal) y producto vendido abajo del costo (precio capturado mal).
MALOS = [
    {"hora": 3, "motivo_esperado": "hora_fuera_de_horario"},
    {"piezas": 120, "motivo_esperado": "piezas_fuera_de_rango"},
    {"precio_unitario": 1.0, "motivo_esperado": "vende_abajo_del_costo"},
]


def historial() -> pd.DataFrame:
    with gzip.open(BASE) as f:
        return pd.read_csv(f, dtype={"cliente_fiado": str, "evento": str},
                           parse_dates=["fecha"])


def lote_del_dia(previo: pd.DataFrame, fecha: pd.Timestamp | None = None,
                 semilla: int | None = None) -> pd.DataFrame:
    """Tickets de un día nuevo, numerados después del último, con 3 malos al final."""
    fecha = fecha or previo["fecha"].max() + pd.Timedelta(days=1)
    dia = ventas_demo.generar(desde=fecha, hasta=fecha,
                              semilla=semilla if semilla is not None else int(time.time()))
    ultimo = int(previo["ticket"].str[1:].astype(int).max())
    numeros = dia["ticket"].str[1:].astype(int)
    dia["ticket"] = [f"T{ultimo + n:07d}" for n in numeros]
    siguiente = ultimo + int(numeros.max())
    malos = []
    for i, cambio in enumerate(MALOS, start=1):
        fila = dia.iloc[0].to_dict()
        fila.update({k: v for k, v in cambio.items() if k != "motivo_esperado"})
        fila["ticket"] = f"T{siguiente + i:07d}"
        malos.append(fila)
    return pd.concat([dia, pd.DataFrame(malos)], ignore_index=True)


def cerrar_caja() -> None:
    previo = historial()
    lote = lote_del_dia(previo)
    fecha = lote["fecha"].max().date()
    print(f"1) Llega la caja del {fecha}: {len(lote)} tickets nuevos "
          f"({len(MALOS)} con errores a propósito)")
    todo = pd.concat([previo, lote], ignore_index=True)
    buffer = io.StringIO()
    todo.to_csv(buffer, index=False)
    shutil.rmtree(EN_VIVO, ignore_errors=True)
    ruta = bronce.guardar("pos_demo", buffer.getvalue().encode("utf-8"),
                          {"descripcion": f"demo en vivo: caja del {fecha}",
                           "generador": "demo/caja_del_dia.py"},
                          subruta="en_vivo", nombre=f"caja_{fecha}", ext="csv")
    meta = ejecutar._meta(ruta)
    print(f"2) Bronce: {ruta.relative_to(config.RAIZ)} · SHA-256 {meta['sha256'][:16]}…")
    print("3) Puerta de calidad y capa oro:")
    ejecutar.main()
    cuarentena = pd.read_csv(config.RAIZ / "data" / "cuarentena" / "ventas.csv")
    nuevos = cuarentena[pd.to_datetime(cuarentena["fecha"]).dt.date == fecha]
    print(f"\n4) En cuarentena del {fecha}: {len(nuevos)} tickets, con su motivo:")
    for _, r in nuevos.iterrows():
        # Una regla de fila completa repite el motivo en cada columna: se muestra una vez.
        reglas = sorted({parte.split(": ")[-1] for parte in str(r["motivo"]).split(" | ")})
        print(f"   {r['ticket']} · {r['producto']} · {', '.join(reglas)}")
    oro = pd.read_csv(config.DIR_ORO / "ventas_diarias.csv", parse_dates=["fecha"])
    hoy = oro[oro["fecha"].dt.date == fecha]
    print(f"\n5) Capa oro, {fecha}: {int(hoy['tickets'].sum())} tickets, "
          f"venta ${hoy['venta'].sum():,.2f}, ganancia ${hoy['ganancia'].sum():,.2f}")
    print("   Linaje:", hoy[["fuente", "archivo_bronce"]].iloc[0].to_dict())
    print("\n6) Recarga el tablero (tecla R en Streamlit): el día nuevo ya aparece.")


def deshacer() -> None:
    shutil.rmtree(EN_VIVO, ignore_errors=True)
    ejecutar.main()
    print("Demo deshecha: se borró la captura en vivo y se regeneró todo desde la demo base.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--deshacer", action="store_true")
    deshacer() if ap.parse_args().deshacer else cerrar_caja()
