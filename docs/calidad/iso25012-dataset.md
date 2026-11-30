# ISO/IEC 25012 del dataset publicado · E3

## Evaluación del paquete publicado en Git

Medición del 30 de noviembre de 2026 sobre `bcd64a23ed17f67c7efcfe05e1a32d74b8428af5`,
obtenido mediante `git fetch origin` y `git archive`. El paquete y el
datasheet son iguales en ese SHA y en `origin/respaldo-e3` al 059151f.
Se usaron Python 3.15.2, pandas 3.1.1 y NumPy 2.5.5.

| Característica | Resultado observado | Alcance y evidencia |
|---|---|---|
| Exactitud | **1 295/1 295** filas reconciliadas con los agregados de bronce. **684/684** filas diarias coinciden con Open-Meteo en temperatura y lluvia. | Comparación por clave, con tolerancia absoluta de `1e-8` para valores numéricos y reglas de negocio aplicables sin violaciones. Mide fidelidad al origen sintético y a la captura de clima. |
| Completitud | **684/684** fechas y días con ambos campos climáticos. **575/575** combinaciones producto-mes observadas; **0** nulos en campos obligatorios. | Rango declarado del 1-ene-2025 al 15-nov-2026 y producto cartesiano de 25 productos y 23 meses observados. Evento vacío representa día normal. |
| Consistencia | **0** claves duplicadas en las cinco tablas. Ventas diarias, producto-mes y margen coinciden en **264 785 piezas**, **6 114 600.00 MXN** de venta y **1 522 863.30 MXN** de ganancia. | Eventos reconcilia ambas sumas y 684 días. La suma de días por día de semana también es 684. Los promedios por evento y semana coinciden por clave con el recálculo. |
| Credibilidad | **1 295/1 295** filas con linaje `pos_demo` y **0/1 295** con origen de venta real. | README y datasheet declaran simulación. El SHA-256 del contenido de ventas descomprimido coincide con el metadato. El clima fue contrastado contra su captura de bronce. |
| Actualidad | **15 días** entre la última observación de ventas (15-nov) y la evaluación (30-nov). | Captura del archivo de ventas del 23-nov y generación del paquete declarada el 30-nov. |
| Accesibilidad | **5/5** CSV recuperados mediante Git y leídos en pandas. | LICENSE, README, manifiesto y datasheet también legibles. La prueba cubre acceso mediante el remoto configurado y recuperación por SHA. La descarga anónima y el enlace final de entrega quedan por verificar. |
| Conformidad | **5/5** CSV UTF-8 con columnas y filas según el manifiesto; **0** fechas, meses o marcas de captura inválidos en las reglas verificadas. | Se comprobó presencia de licencia, README, manifiesto y datasheet. El README menciona «quincena» como ejemplo de evento; los valores observados son día normal, `cabalgata`, `fiestas_charrotaurinas` y `navidad`. Conviene alinear esa descripción con el CSV. |

### Huellas de los archivos evaluados

| Archivo | Filas | SHA-256 |
|---|---:|---|
| `ventas_diarias.csv` | 684 | `a7b44660002e62aa6422fb9fc20368d4501fabae237461002a535efa55d98c63` |
| `ventas_producto_mes.csv` | 575 | `4d06825283516e462a411591d3df262066368598a394a42a87aded33c48c6375` |
| `margen_por_producto.csv` | 25 | `3f93357084a76cd8e8c0c90a18962c8531d0b08fd96be06c2bacbdd17994e5fa` |
| `ventas_por_evento.csv` | 4 | `63fdb04e0ccf4985808f3d4b11cc86a2b6057eb13e254ffb5e9c07e93418bd1d` |
| `ventas_por_dia_semana.csv` | 7 | `5171a39e344da3661448118a7f727b1f2b2ff776d7ee554a0546d07b0034dd6f` |

### Reproducción

Preparar la copia temporal de `bcd64a2` con los comandos de archivado de
[métricas E3](metricas-E3.md). Desde la raíz de Calidad, en la misma sesión
de PowerShell:

```powershell
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
Push-Location "$root/bcd64a2"
try {
@'
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

base = Path("data/publicado")
manifest = json.loads((base / "manifiesto.json").read_text(encoding="utf-8"))
keys = {
    "ventas_diarias": ["fecha", "evento"],
    "ventas_producto_mes": ["mes", "producto", "categoria"],
    "margen_por_producto": ["producto", "categoria"],
    "ventas_por_evento": ["evento"],
    "ventas_por_dia_semana": ["dia_semana"],
}
linaje = ["fuente", "archivo_bronce", "capturado_utc"]
tablas = {}
for nombre, llave in keys.items():
    path = base / f"{nombre}.csv"
    df = pd.read_csv(path, keep_default_na=False, na_values=[""])
    if "evento" in df:
        df["evento"] = df["evento"].fillna("")
    tablas[nombre] = df
    medida = df.drop(columns=[c for c in ("temp_max_c", "lluvia_mm") if c in df])
    conformidad = len(df) == manifest["tablas"][nombre]["filas"]
    conformidad &= list(df) == manifest["tablas"][nombre]["columnas"]
    print(nombre, len(df), medida.isna().sum().sum(), df.duplicated(llave + linaje).sum(),
          conformidad, hashlib.sha256(path.read_bytes()).hexdigest())

dia, mes, margen, evento, semana = tablas.values()
fecha = pd.to_datetime(dia["fecha"], format="%Y-%m-%d", errors="coerce")
rango = pd.date_range("2025-01-01", "2026-11-15")
print("fechas, clima, desfase:", fecha.nunique(), len(rango), len(rango.difference(fecha)),
      dia[["temp_max_c", "lluvia_mm"]].notna().all(axis=1).sum(),
      (pd.Timestamp("2026-11-30") - fecha.max()).days)
print("producto-mes:", len(mes), mes["producto"].nunique() * mes["mes"].nunique())
print("linaje:", pd.concat([t[linaje] for t in tablas.values()]).value_counts().to_dict())
print("fechas/mes inválidos:", fecha.isna().sum(),
      (~mes["mes"].str.fullmatch(r"\d{4}-(0[1-9]|1[0-2])")).sum())
print("fechas captura inválidas:", sum(
    (~t["capturado_utc"].str.endswith("+00:00")
     | pd.to_datetime(t["capturado_utc"], utc=True, errors="coerce").isna()).sum()
    for t in tablas.values()
))
print("reglas ventas:", int(((dia["tickets"] <= 0) | (dia["piezas"] < dia["tickets"])
      | (dia["venta_fiado"] < 0) | (dia["venta_fiado"] > dia["venta"])).sum()),
      [int(((t["venta"] < t["ganancia"]) | (t["ganancia"] < 0) | (t["piezas"] <= 0)).sum())
       for t in (dia, mes, margen)])
print("totales:", [tuple(t[["piezas", "venta", "ganancia"]].sum().round(2))
                   for t in (dia, mes, margen)],
      evento[["dias", "venta_total", "ganancia_total"]].sum().round(2).to_dict(),
      int(semana["dias"].sum()))
print("eventos:", evento["evento"].tolist())
print("días semana:", semana["dia_semana"].tolist())

raw = pd.read_csv("data/bronce/pos_demo/demo/tickets_demo.csv.gz", keep_default_na=False)
raw["importe"] = raw["piezas"] * raw["precio_unitario"]
raw["ganancia"] = raw["piezas"] * (raw["precio_unitario"] - raw["costo_unitario"])
raw["fiado"] = raw["importe"].where(raw["forma_pago"].eq("fiado"), 0)
raw["mes"] = raw["fecha"].str[:7]
ventas = dict(piezas=("piezas", "sum"), venta=("importe", "sum"),
              ganancia=("ganancia", "sum"))
diaria = raw.groupby(keys["ventas_diarias"]).agg(
    **ventas, tickets=("ticket", "nunique"), venta_fiado=("fiado", "sum")).reset_index()
diaria["dia_semana"] = pd.to_datetime(diaria["fecha"]).dt.day_name()
por_mes = raw.groupby(keys["ventas_producto_mes"]).agg(**ventas).reset_index()
por_producto = raw.groupby(keys["margen_por_producto"]).agg(
    **ventas, tickets=("ticket", "nunique")).reset_index()
por_producto["margen_pct"] = (100 * por_producto["ganancia"] / por_producto["venta"]).round(2)
por_evento = diaria.groupby("evento").agg(
    dias=("fecha", "nunique"), venta_total=("venta", "sum"),
    venta_promedio_dia=("venta", "mean"), ganancia_total=("ganancia", "sum")).reset_index()
por_evento["venta_promedio_dia"] = por_evento["venta_promedio_dia"].round(2)
por_semana = diaria.groupby("dia_semana").agg(
    dias=("fecha", "nunique"), venta_promedio=("venta", "mean"),
    ganancia_promedio=("ganancia", "mean")).reset_index().round(2)
for (nombre, llave), esperado in zip(keys.items(), (diaria, por_mes, por_producto, por_evento,
                                                   por_semana), strict=True):
    comparado = tablas[nombre].merge(esperado, on=llave, suffixes=("_pub", "_raw"),
                                    validate="one_to_one", how="outer", indicator=True)
    iguales = comparado["_merge"].eq("both").to_numpy(copy=True)
    for col in esperado.columns.difference(llave):
        pub, origen = comparado[f"{col}_pub"], comparado[f"{col}_raw"]
        if pd.api.types.is_numeric_dtype(origen):
            iguales &= np.isclose(pub, origen, rtol=0, atol=1e-8)
        else:
            iguales &= pub.eq(origen).to_numpy()
    print("reconciliación:", nombre, int(iguales.sum()), len(comparado))

import gzip

raw_path = Path("data/bronce/pos_demo/demo/tickets_demo.csv.gz")
meta = json.loads(raw_path.with_name("tickets_demo.meta.json").read_text(encoding="utf-8"))
with gzip.open(raw_path, "rb") as archivo:
    print("hash ventas coincide:", hashlib.sha256(archivo.read()).hexdigest() == meta["sha256"])
clima_path = Path("data/bronce/open_meteo/2026-11/clima_2025-01-01_2026-11-24.json.gz")
with gzip.open(clima_path, "rt", encoding="utf-8") as archivo:
    clima = json.load(archivo)["daily"]
clima = pd.DataFrame({"fecha": clima["time"], "temp": clima["temperature_2m_max"],
                      "lluvia": clima["precipitation_sum"]})
cruce = dia.merge(clima, on="fecha", how="left", validate="one_to_one")
print("clima coincide:", int((cruce["temp_max_c"].eq(cruce["temp"])
                              & cruce["lluvia_mm"].eq(cruce["lluvia"])).sum()), len(cruce))
print("documentos leíbles:", [
    str(path) for path in (base / "LICENSE", base / "README.md", base / "manifiesto.json",
                           Path("docs/E3/datasheet.md")) if path.read_text(encoding="utf-8")
])
print("CSV UTF-8:", sum(bool(path.read_text(encoding="utf-8")) for path in base.glob("*.csv")))
'@ | & $py -B -
} finally { Pop-Location }
```

## Registro histórico de la primera inspección

El 30 de noviembre de 2026 se consultaron el árbol de trabajo y las
referencias locales `HEAD` (`ded247c`), `origin/main` (`23db671`),
`origin/julio-datos` (`e05a470`) y `origin/angel-analisis` (`60b5577`).
En el árbol de trabajo y en esas referencias no aparecieron `data/publicado/`
ni `docs/E3/datasheet.md`. La comprobación se hizo con `Test-Path` y con
`git ls-tree -r --name-only <ref> data/publicado docs/E3`. La disponibilidad
del paquete en un destino externo queda por verificar cuando el responsable de Datos comparta
el enlace.

Las mediciones del [oro de E2](iso25012.md) documentan el método previo.
La evaluación interna figura arriba. El cierre de R4 queda pendiente de la
auditoría externa.

## Protocolo de evaluación

Fijar el SHA o la versión publicada, fecha de evaluación, enlace y hashes de
los archivos descargados. Levantar un inventario con formato, tamaño, tablas,
granularidad y filas. Usar el README, el datasheet y el contrato para fijar
claves, columnas obligatorias, periodo esperado, unidades y reglas aplicables.
Registrar las versiones del lector y conservar el comando y su salida.

| Característica | Medida propuesta | Evidencia necesaria |
|---|---|---|
| Exactitud | Filas con violaciones sobre filas evaluables, por regla. Diferencias frente al origen cuando se pueda reconciliar. | Reglas y entradas fijadas en plata o bronce. Para ventas sintéticas, se puede verificar la fidelidad al origen sintético y queda indeterminada la correspondencia con ventas reales. |
| Completitud | Nulos en campos obligatorios sobre celdas obligatorias, por columna. Claves o fechas presentes sobre las esperadas. | Esquema y universo documentado. Si hay clima, usar el periodo esperado para esa fuente e informar su cobertura aparte. |
| Consistencia | Claves duplicadas y diferencias entre agregados que representan el mismo periodo y granularidad. | Clave por tabla, fórmulas, unidades y tablas reconciliables. |
| Credibilidad | Filas con fuente declarada o verificable sobre filas evaluadas, y distribución por fuente cuando esté disponible. | Campos de procedencia o documentación por archivo y declaración explícita del origen sintético. |
| Actualidad | Días desde la última observación hasta la fecha de evaluación, por fuente. | Fecha de observación y, por separado, fecha de captura y publicación cuando estén disponibles. |
| Accesibilidad | Archivos anunciados que un tercero puede descargar y leer sobre el total anunciado. | Enlace público, códigos de salida, archivos descargados y pasos de lectura del README. |
| Conformidad | Archivos conformes sobre archivos evaluados y valores no conformes sobre valores evaluables, por regla. | Formato, tipos, claves, fechas, unidades y dominios pactados. Verificar presencia y coherencia de licencia, README y datasheet. |

Registrar por medida la tabla, regla, numerador, denominador, valor, revisión
y evidencia. Usar «pendiente» si falta un insumo, «no aplica» si la regla
queda fuera del alcance declarado y «sin observaciones evaluables» si el
denominador es cero. Acordar las metas antes de calificar. Como comprobación
de publicación, revisar también texto libre y campos identificadores según
la [política de ética de datos](../etica-datos.md).

**Pendiente de cierre:** comprobar el enlace final de entrega y repetir
la medición si la integración cambia alguno de los hashes del paquete.
