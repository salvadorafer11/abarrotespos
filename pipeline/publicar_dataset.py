"""Publicación del dataset curado — E3 (tarea J4).

Toma las tablas de la capa oro y arma `data/publicado/`: el dataset limpio que cualquier
tercero puede descargar y usar, con su licencia y su README.

    python -m pipeline.publicar_dataset

Qué se publica y qué NO (y por qué) — esto es lo que sostiene el datasheet:

  SE PUBLICA  ventas_diarias, ventas_producto_mes, margen_por_producto,
              ventas_por_evento, ventas_por_dia_semana.
              Salen de tickets sintéticos que generamos nosotros (semilla 42), así que
              podemos licenciarlos. El clima que acompaña a ventas_diarias viene de
              Open-Meteo, que es CC BY 4.0: compatible, solo exige atribución.

  NO SE PUBLICA
    * fiados_por_cliente — aunque las claves están anonimizadas (F001…), es información
      de deuda por cliente. Publicarla no aporta al uso declarado del dataset y sí abre
      un riesgo de reidentificación si alguien la cruza con otra fuente. Principio de
      minimización: si no hace falta, no se publica.
    * competencia_tienda_piloto — se deriva de OpenStreetMap, que es **ODbL**. Esa licencia
      obliga a compartir las obras derivadas bajo ODbL, así que NO se puede redistribuir
      dentro de un paquete CC BY 4.0. Mezclarlas sería una violación de licencia.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

from extractores import config

DESTINO = config.RAIZ / "data" / "publicado"
# El paquete declara datos sintéticos y licencia CC BY 4.0: solo se publica si TODAS las filas
# vienen de la demo. Ventas reales de un cliente nunca se publican con esta declaración (H5).
FUENTES_PERMITIDAS = {"pos_demo"}

PUBLICABLES = {
    "ventas_diarias": "Una fila por día y evento: tickets, piezas, venta, ganancia, "
                      "venta fiada, día de la semana y el clima de ese día.",
    "ventas_producto_mes": "Una fila por mes y producto: piezas, venta y ganancia.",
    "margen_por_producto": "Una fila por producto: piezas, tickets, venta, ganancia y "
                           "margen porcentual, ordenado por ganancia.",
    "ventas_por_evento": "Una fila por evento (quincena, cabalgata, normal): días, venta "
                         "total, venta promedio por día y ganancia.",
    "ventas_por_dia_semana": "Una fila por día de la semana: venta y ganancia promedio.",
}

EXCLUIDAS = {
    "fiados_por_cliente": "información de deuda por cliente; minimización de datos",
    "competencia_tienda_piloto": "derivada de OpenStreetMap (ODbL), incompatible con CC BY 4.0",
}

LICENCIA = """Creative Commons Attribution 4.0 International (CC BY 4.0)

Copyright (c) 2026 Equipo AbarrotesPOS — TecNM campus Colima

Eres libre de compartir y adaptar este material para cualquier propósito, incluso
comercial, siempre que des el crédito correspondiente.

Texto completo de la licencia: https://creativecommons.org/licenses/by/4.0/legalcode.es

ATRIBUCIÓN DE TERCEROS
----------------------
Las columnas de clima (temp_max_c, lluvia_mm) de `ventas_diarias.csv` provienen de
Open-Meteo (https://open-meteo.com), publicadas bajo CC BY 4.0. Si reutilizas esas
columnas, conserva también esa atribución.

NO INCLUIDO
-----------
Este paquete NO contiene datos derivados de OpenStreetMap. La tabla de competencia
geográfica del proyecto se deriva de OSM, que se publica bajo ODbL, licencia que exige
compartir las obras derivadas bajo los mismos términos y por lo tanto no puede
redistribuirse dentro de un paquete CC BY 4.0.
"""


def _readme(filas: dict[str, int], generado: str) -> str:
    tabla = "\n".join(
        f"| `{n}.csv` | {filas.get(n, 0):,} | {d} |" for n, d in PUBLICABLES.items())
    excl = "\n".join(f"- `{n}`: {motivo}" for n, motivo in EXCLUIDAS.items())
    return f"""# Dataset AbarrotesPOS — ventas de tienda de abarrotes

**Licencia:** CC BY 4.0 (ver `LICENSE`) · **Generado:** {generado}
**Ficha técnica completa (datasheet):** `docs/E3/datasheet.md` del repositorio.

## ⚠️ Lo primero que debes saber

Las ventas de este dataset son **sintéticas**, generadas con un simulador propio
(`pipeline/ventas_demo.py`, semilla 42) que reproduce patrones reales de una tienda de
abarrotes mexicana: más venta en quincena, más en fin de semana, picos en eventos locales
y un porcentaje de ventas fiadas. **No son transacciones de un negocio real.** Sirven para
aprender, hacer pruebas y comparar métodos; **no** para estimar el mercado real ni para
tomar decisiones de negocio.

## Archivos

| Archivo | Filas | Contenido |
|---|---:|---|
{tabla}

Cada tabla conserva sus columnas de **linaje** (`fuente`, `archivo_bronce`, `capturado_utc`):
con ellas cualquier cifra se rastrea hasta el archivo crudo del que salió y su SHA-256.

## Qué NO se incluye y por qué

{excl}

## Cómo se reproduce

```bash
python -m pipeline.ejecutar          # bronce -> plata -> capa oro
python -m pipeline.publicar_dataset  # capa oro -> data/publicado/
```

## Cómo citarlo

> Equipo AbarrotesPOS (2026). *Dataset AbarrotesPOS — ventas de tienda de abarrotes*
> (datos sintéticos). TecNM campus Colima. CC BY 4.0.
"""


class PublicacionBloqueada(SystemExit):
    """La publicación no se hace y el paquete anterior queda intacto."""


def validar(oro: Path) -> dict[str, pd.DataFrame]:
    """Exige las cinco tablas y que todas sean de la demo, antes de tocar nada (H5, H6)."""
    faltan = [n for n in PUBLICABLES if not (oro / f"{n}.csv").exists()]
    if faltan:
        raise PublicacionBloqueada(
            f"Publicación cancelada: faltan {', '.join(faltan)} en {oro}. "
            "Corre antes: python -m pipeline.ejecutar. El paquete anterior no se tocó.")
    tablas = {n: pd.read_csv(oro / f"{n}.csv") for n in PUBLICABLES}
    for nombre, df in tablas.items():
        fuentes = set(df["fuente"].dropna().astype(str)) if "fuente" in df else set()
        ajenas = fuentes - FUENTES_PERMITIDAS
        if ajenas:
            raise PublicacionBloqueada(
                f"Publicación bloqueada: {nombre} trae fuente {sorted(ajenas)}. El paquete "
                "declara ventas sintéticas bajo CC BY 4.0; con ventas reales no se publica.")
    return tablas


def main(oro: Path | None = None, destino: Path | None = None) -> None:
    oro = Path(oro or config.DIR_ORO)
    destino = Path(destino or DESTINO)
    tablas = validar(oro)
    generado = datetime.now(UTC).strftime("%Y-%m-%d")
    # Se arma en una carpeta temporal y solo al final reemplaza a la publicada: nunca queda
    # un paquete a medias ni un CSV viejo que ya no esté en el manifiesto (H6).
    temporal = destino.with_name(destino.name + ".tmp")
    shutil.rmtree(temporal, ignore_errors=True)
    temporal.mkdir(parents=True)
    filas, detalle = {}, {}
    for nombre, df in tablas.items():
        df.to_csv(temporal / f"{nombre}.csv", index=False)
        filas[nombre] = len(df)
        detalle[nombre] = {"filas": len(df), "columnas": list(df.columns)}
        print(f"  publicado  {nombre}.csv  ({len(df):,} filas)")

    for nombre, motivo in EXCLUIDAS.items():
        print(f"  EXCLUIDO   {nombre}  — {motivo}")

    (temporal / "LICENSE").write_text(LICENCIA, encoding="utf-8")
    (temporal / "README.md").write_text(_readme(filas, generado), encoding="utf-8")
    (temporal / "manifiesto.json").write_text(json.dumps(
        {"generado": generado, "licencia": "CC BY 4.0", "tablas": detalle,
         "excluidas": EXCLUIDAS, "naturaleza": "ventas sinteticas (semilla 42)",
         "fuentes": sorted(FUENTES_PERMITIDAS)},
        indent=2, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(destino, ignore_errors=True)
    temporal.rename(destino)
    print(f"\nDataset publicado en {destino} ({sum(filas.values()):,} filas en total)")


if __name__ == "__main__":
    main()
