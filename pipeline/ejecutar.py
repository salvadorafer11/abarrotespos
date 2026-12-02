"""Pipeline completo: bronce -> puerta de calidad -> plata -> oro (con linaje).

    python -m pipeline.ejecutar

Cada fila de oro conserva `fuente`, `archivo_bronce` y `capturado_utc`: con eso cualquier
cifra del tablero se rastrea hasta el archivo crudo y su SHA-256 (ver *.meta.json).
"""

import gzip
import io
import json
import math
from pathlib import Path

import pandas as pd

try:  # pandera >= 0.24
    import pandera.pandas as pa
except ImportError:
    import pandera as pa

from extractores import bronce, config
from pipeline import geo, precios, ventas_demo

ESQUEMA_VENTAS = pa.DataFrameSchema(
    {
        "ticket": pa.Column(str, pa.Check.str_matches(r"^T\d{7}$", error="ticket_formato")),
        "fecha": pa.Column("datetime64[ns]", coerce=True),
        "hora": pa.Column(int, pa.Check.in_range(6, 23, error="hora_fuera_de_horario")),
        "producto": pa.Column(str, pa.Check.str_length(min_value=2)),
        "categoria": pa.Column(str),
        "piezas": pa.Column(int, pa.Check.in_range(1, 50, error="piezas_fuera_de_rango")),
        "precio_unitario": pa.Column(float, pa.Check.in_range(0.5, 2000, error="precio_rango")),
        "costo_unitario": pa.Column(float, pa.Check.gt(0, error="costo_no_positivo")),
        "forma_pago": pa.Column(str, pa.Check.isin(["contado", "fiado"], error="forma_pago")),
        "cliente_fiado": pa.Column(str, nullable=True),
        "evento": pa.Column(str, nullable=True),
        "fuente": pa.Column(str, pa.Check.isin(["pos_demo", "pos_cliente"])),
        "archivo_bronce": pa.Column(str),
        "capturado_utc": pa.Column(str),
    },
    checks=[pa.Check(lambda d: d["precio_unitario"] >= d["costo_unitario"],
                     element_wise=False, error="vende_abajo_del_costo")],
    strict=True,
)


def _ultimo(fuente, patron):
    archivos = sorted((config.DIR_BRONCE / fuente).rglob(patron))
    return archivos[-1] if archivos else None


def _meta(ruta):
    nombre = ruta.name.split(".")[0]
    return json.loads((ruta.parent / f"{nombre}.meta.json").read_text(encoding="utf-8"))


def ventas_a_bronce(clima=None):
    """Genera la demo y la guarda en bronce (si ya existe la misma, no se duplica)."""
    df = ventas_demo.generar(clima=clima)
    contenido = df.to_csv(index=False).encode("utf-8")
    return bronce.guardar("pos_demo", contenido, {"descripcion": "tickets sinteticos semilla 42",
                                                  "generador": "pipeline/ventas_demo.py"},
                          subruta="demo", nombre="tickets_demo", ext="csv")


def validar(df, esquema):
    try:
        return esquema.validate(df, lazy=True), df.iloc[0:0].assign(motivo="")
    except pa.errors.SchemaErrors as e:
        casos = e.failure_cases.dropna(subset=["index"])
        motivos = (casos.assign(r=casos["column"].astype(str) + ": " + casos["check"].astype(str))
                   .groupby("index")["r"].agg(lambda r: " | ".join(sorted(set(r)))))
        idx = motivos.index.astype(int)
        return df.drop(index=idx), df.loc[idx].assign(motivo=motivos.to_numpy())


# E3 (optimización): columnas de texto que se repiten millones de veces. Guardarlas como
# `category` baja la memoria del DataFrame de plata de 29.3 MB a 9.8 MB (3x) y acelera
# tanto las agrupaciones como la escritura en Parquet.
COLUMNAS_CATEGORICAS = ["producto", "categoria", "forma_pago", "evento",
                        "fuente", "archivo_bronce", "capturado_utc"]


def a_categoria(df):
    """Convierte a `category` las columnas de texto repetido (después de validar)."""
    presentes = [c for c in COLUMNAS_CATEGORICAS if c in df.columns]
    return df.astype({c: "category" for c in presentes})


def plata_ventas(ruta):
    with gzip.open(ruta, "rb") as f:
        crudo = io.BytesIO(f.read())
    try:  # E3 (optimización): el motor de pyarrow lee este CSV 3.7x más rápido
        df = pd.read_csv(crudo, dtype={"cliente_fiado": str, "evento": str},
                         engine="pyarrow")
    except Exception:  # si no hay pyarrow, el motor normal da exactamente lo mismo
        crudo.seek(0)
        df = pd.read_csv(crudo, dtype={"cliente_fiado": str, "evento": str})
    df[["cliente_fiado", "evento"]] = df[["cliente_fiado", "evento"]].fillna("")
    df["fecha"] = pd.to_datetime(df["fecha"])
    df["archivo_bronce"] = ruta.name
    df["capturado_utc"] = _meta(ruta)["capturado_utc"]
    buenos, malos = validar(df, ESQUEMA_VENTAS)   # validar con str, luego comprimir tipos
    return a_categoria(buenos), malos


def plata_clima():
    ruta = _ultimo("open_meteo", "*.json.gz")
    if not ruta:
        return pd.DataFrame(columns=["fecha", "temp_max_c", "temp_min_c", "lluvia_mm"])
    d = json.loads(gzip.open(ruta).read())["daily"]
    return pd.DataFrame({
        "fecha": pd.to_datetime(d["time"]), "temp_max_c": d["temperature_2m_max"],
        "temp_min_c": d["temperature_2m_min"], "lluvia_mm": d["precipitation_sum"],
        "fuente": "open_meteo", "archivo_bronce": ruta.name,
        "capturado_utc": _meta(ruta)["capturado_utc"],
    })


def _distancia_m(lat1, lon1, lat2, lon2):
    r = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * r * math.asin(math.sqrt(a))


def plata_tiendas():
    ruta = _ultimo("osm_overpass", "*.json.gz")
    if not ruta:
        return pd.DataFrame(columns=["osm_id", "nombre", "giro", "lat", "lon"])
    elementos = json.loads(gzip.open(ruta).read())["elements"]
    filas = []
    for el in elementos:
        lat = el.get("lat") or el.get("center", {}).get("lat")
        lon = el.get("lon") or el.get("center", {}).get("lon")
        if lat is None:
            continue
        t = el.get("tags", {})
        filas.append({"osm_id": f"{el['type']}/{el['id']}", "nombre": t.get("name", "(sin nombre)"),
                      "giro": t.get("shop", ""), "lat": lat, "lon": lon})
    df = pd.DataFrame(filas).drop_duplicates("osm_id")
    tp = config.TIENDA_PILOTO
    df["distancia_piloto_m"] = [round(_distancia_m(tp["lat"], tp["lon"], a, b))
                                for a, b in zip(df["lat"], df["lon"], strict=True)]
    df["competencia_directa"] = df["distancia_piloto_m"] <= config.RADIO_COMPETENCIA_M
    return df.assign(fuente="osm_overpass", archivo_bronce=ruta.name,
                     capturado_utc=_meta(ruta)["capturado_utc"])


def oro(ventas, clima):
    """Capa oro: tablas agregadas listas para negocio, cada una con su linaje.

    E3 (optimización): `venta_fiado` se calculaba con un `lambda` por grupo que hacía un
    `.loc` sobre el DataFrame completo en cada iteración (0.508 s). Se sustituyó por una
    columna auxiliar vectorizada (`importe_fiado`) que se suma como cualquier otra: 0.046 s,
    11x más rápido y con el resultado idéntico. Los `groupby` llevan `observed=True` porque
    las llaves ahora son `category` y sin eso pandas generaría todas las combinaciones.
    """
    v = ventas.assign(importe=ventas["piezas"] * ventas["precio_unitario"],
                      ganancia=ventas["piezas"] * (ventas["precio_unitario"]
                                                   - ventas["costo_unitario"]))
    # Vectorización: el importe solo cuenta como fiado cuando la forma de pago lo es.
    v["importe_fiado"] = v["importe"].where(v["forma_pago"].astype(str).eq("fiado"), 0.0)
    linaje = ["fuente", "archivo_bronce", "capturado_utc"]

    diarias = (v.groupby(["fecha", "evento", *linaje], as_index=False, observed=True)
               .agg(tickets=("ticket", "nunique"), piezas=("piezas", "sum"),
                    venta=("importe", "sum"), ganancia=("ganancia", "sum"),
                    venta_fiado=("importe_fiado", "sum")))
    diarias["dia_semana"] = diarias["fecha"].dt.day_name()
    if len(clima):
        # El clima trae su propio linaje (H4 de la auditoría cruzada): se conserva aparte del
        # de las ventas para poder rastrear temperatura y lluvia hasta su archivo de Open-Meteo.
        cols = ["fecha", "temp_max_c", "lluvia_mm"]
        renombre = {c: f"clima_{c}" for c in linaje if c in clima.columns}
        diarias = diarias.merge(clima[cols + list(renombre)].rename(columns=renombre),
                                on="fecha", how="left")
    producto_mes = (v.assign(mes=v["fecha"].dt.to_period("M").astype(str))
                    .groupby(["mes", "producto", "categoria", *linaje], as_index=False,
                             observed=True)
                    .agg(piezas=("piezas", "sum"), venta=("importe", "sum"),
                         ganancia=("ganancia", "sum")))
    fiados = (v[v["forma_pago"].astype(str) == "fiado"]
              .groupby(["cliente_fiado", *linaje], as_index=False, observed=True)
              .agg(compras=("ticket", "nunique"), adeudo_bruto=("importe", "sum")))

    # --- Tablas nuevas de la capa oro (E3) ---------------------------------------
    # Qué producto deja más dinero (no el que más se vende: no siempre es el mismo).
    margen = (v.groupby(["producto", "categoria", *linaje], as_index=False, observed=True)
              .agg(piezas=("piezas", "sum"), tickets=("ticket", "nunique"),
                   venta=("importe", "sum"), ganancia=("ganancia", "sum")))
    margen["margen_pct"] = (margen["ganancia"] / margen["venta"] * 100).round(2)
    margen = margen.sort_values("ganancia", ascending=False).reset_index(drop=True)

    # Cuánto levanta cada evento (quincena, cabalgata) contra un día cualquiera.
    por_evento = (diarias.groupby(["evento", *linaje], as_index=False, observed=True)
                  .agg(dias=("fecha", "nunique"), venta_total=("venta", "sum"),
                       venta_promedio_dia=("venta", "mean"),
                       ganancia_total=("ganancia", "sum")))
    por_evento["venta_promedio_dia"] = por_evento["venta_promedio_dia"].round(2)

    # Patrón de la semana: qué días conviene surtir y poner más gente.
    por_dia = (diarias.groupby(["dia_semana", *linaje], as_index=False, observed=True)
               .agg(dias=("fecha", "nunique"), venta_promedio=("venta", "mean"),
                    ganancia_promedio=("ganancia", "mean")))
    por_dia[["venta_promedio", "ganancia_promedio"]] = (
        por_dia[["venta_promedio", "ganancia_promedio"]].round(2))

    return {"ventas_diarias": diarias, "ventas_producto_mes": producto_mes,
            "fiados_por_cliente": fiados, "margen_por_producto": margen,
            "ventas_por_evento": por_evento, "ventas_por_dia_semana": por_dia}


def main(base=None):
    base = Path(base) if base else config.RAIZ / "data"
    for d in ("plata", "oro", "cuarentena"):
        (base / d).mkdir(parents=True, exist_ok=True)
    clima = plata_clima()
    # Prioridad: ventas reales del cliente > demo ya capturada > generar la demo una vez.
    ruta = (_ultimo("pos_cliente", "*.csv.gz") or _ultimo("pos_demo", "*.csv.gz")
            or ventas_a_bronce(clima))
    ventas, rechazados = plata_ventas(ruta)
    tiendas = plata_tiendas()
    # E3 (optimización): plata de ventas en Parquet. Es intermedia (nadie la lee como CSV)
    # y el cambio la escribe 14x más rápido (0.612 s -> 0.043 s) ocupando 17x menos disco
    # (18.6 MB -> 1.1 MB). La capa oro se queda en CSV porque el tablero, el rastreo de
    # linaje y las mediciones de Calidad la leen así.
    ventas.to_parquet(base / "plata" / "ventas.parquet", compression="snappy", index=False)
    clima.to_csv(base / "plata" / "clima_diario.csv", index=False)
    tiendas.to_csv(base / "plata" / "tiendas_zona.csv", index=False)
    rechazados.to_csv(base / "cuarentena" / "ventas.csv", index=False)
    for nombre, tabla in oro(ventas, clima).items():
        tabla.to_csv(base / "oro" / f"{nombre}.csv", index=False)
    competencia = geo.competencia(tiendas)  # J2: sjoin de GeoPandas en EPSG:6372
    competencia.to_csv(base / "oro" / "competencia_tienda_piloto.csv", index=False)
    # J6: precios de mercado de PROFECO contra los de la tienda (si ya hay captura en bronce).
    ruta_qqp = _ultimo("profeco_qqp", "*.csv.gz")
    mercado = precios.plata(precios.leer_bronce(ruta_qqp) if ruta_qqp else pd.DataFrame())
    comparativo, cadenas = precios.oro(mercado, ventas)
    mercado.to_csv(base / "plata" / "precios_mercado.csv", index=False)
    comparativo.to_csv(base / "oro" / "comparativo_precios.csv", index=False)
    cadenas.to_csv(base / "oro" / "precios_por_cadena.csv", index=False)
    reporte = {"ventas_en_plata": len(ventas), "ventas_en_cuarentena": len(rechazados),
               "dias_de_clima": len(clima), "tiendas_osm": len(tiendas),
               "competencia_500m": len(competencia),
               "precios_mercado": len(mercado),
               "zona_precios": mercado["zona"].iloc[0] if len(mercado) else "",
               "fuente_ventas": ruta.parent.parent.name}
    (config.DIR_CALIDAD / "reporte-puerta.json").write_text(json.dumps(reporte, indent=2))
    print(json.dumps(reporte, ensure_ascii=False))
    if len(ventas) == 0:
        raise SystemExit("Puerta de calidad: plata vacia")
    return reporte


if __name__ == "__main__":
    main()
