# Métricas de Calidad E3

## Comparativa confirmada

Medición del 30 de noviembre de 2026. Antes `23db6719142244a068c79203162462b856442a0e`,
después `bcd64a23ed17f67c7efcfe05e1a32d74b8428af5`. Cada revisión se ejecutó en
su propio archivo extraído con `git archive`. La ejecución escribió solo
dentro de su directorio nuevo `evidencia-calidad`.

| Indicador | Antes | Después | Diferencia |
|---|---:|---:|---:|
| Filas de entrada aceptadas en plata | 137 867 | 137 867 | 0 |
| Casos de Pandera | 0 | 0 | 0 |
| Casos de Pandera sin índice | 0 | 0 | 0 |
| Filas de ventas en cuarentena, reporte y CSV | 0 | 0 | 0 |
| Diagnósticos de Ruff | 0 | 0 | 0 |

Ruff emitió `[]` y salió con código 0 en ambos árboles. El cero inicial impide
calcular una mejora porcentual. Estos resultados corresponden a la entrada
sintética usada. Ambas corridas procesaron 693 días de clima, 88 comercios y
produjeron 0 filas de competencia para las coordenadas por defecto
(19.2675, −103.7375, sin confirmar).

| Entrada idéntica en ambas corridas | SHA-256 del archivo comprimido |
|---|---|
| `tickets_demo.csv.gz` | `437d97f6b04069091910229f4aa70c4c487044e835dc2d4ec8c9cccc4dc088aa` |
| `clima_2025-01-01_2026-11-24.json.gz` | `5a4bd5efb788b2f557c73463726ce38839fa3df7cf695836395942f91e09fd20` |
| `tiendas_2026-11-23.json.gz` | `7caf868370f0c748cd0ccebe0a5aa5daf48bcb4455f9cf64855eb2b3dbdd8b8a` |

Entorno de ambas corridas: Windows 11, Python 3.15.2, pandas 3.1.1,
NumPy 2.5.5, Pandera 0.36.0, PyArrow 26.0.1, GeoPandas 1.2.0, Shapely 2.2.0,
PyProj 3.8.0, Pyogrio 0.13.0 y Ruff 0.17.6. GeoPandas se instaló en el
entorno virtual con autorización.

### Reproducción de métricas y pruebas

Ejecutar desde la raíz de Calidad en PowerShell. Usar las coordenadas por
defecto, sin variables `TIENDA_LAT` ni `TIENDA_LON`. La ejecución del
pipeline ocurre dentro de cada árbol archivado. La instrumentación llama
a la puerta original después de contar los casos de Pandera.

```powershell
$root = Join-Path ([IO.Path]::GetTempPath()) ('calidad-e3-final-' + [guid]::NewGuid())
New-Item -ItemType Directory $root | Out-Null
foreach ($ref in @('23db671','bcd64a2')) {
  $dst = Join-Path $root $ref
  $archive = Join-Path $root "$ref.tar"
  New-Item -ItemType Directory $dst | Out-Null
  git archive --output=$archive --format=tar $ref
  if ($LASTEXITCODE -ne 0) { throw "archive $ref" }
  tar -xf $archive -C $dst
  if ($LASTEXITCODE -ne 0) { throw "tar $ref" }
}
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
$ruff = (Resolve-Path '.venv/Scripts/ruff.exe').Path
foreach ($ref in @('23db671','bcd64a2')) {
 Push-Location "$root/$ref"
 try {
  $ref
  $json = & $ruff check . --output-format json --no-cache
  $codigo = $LASTEXITCODE
  $json -join "`n"
  "Ruff: salida $codigo"
  @'
import hashlib
import json
from importlib.metadata import version
from pathlib import Path

import pandas as pd

from pipeline import ejecutar as p

salida = Path("evidencia-calidad")
salida.mkdir(exist_ok=False)
p.config.DIR_CALIDAD = salida
validar_original = p.validar
medidas = {}

def medir(df, esquema):
    try:
        esquema.validate(df, lazy=True)
    except p.pa.errors.SchemaErrors as exc:
        casos = exc.failure_cases
        medidas.update(casos_pandera=len(casos),
                       sin_indice=int(casos["index"].isna().sum()),
                       filas_afectadas=int(casos["index"].nunique()))
    else:
        medidas.update(casos_pandera=0, sin_indice=0, filas_afectadas=0)
    return validar_original(df, esquema)

p.validar = medir
p.main(base=salida)
assert medidas, "La puerta no fue invocada"
medidas["cuarentena_csv"] = len(pd.read_csv(salida / "cuarentena/ventas.csv"))
print(json.dumps(medidas))
for fuente in ("pos_cliente", "pos_demo", "open_meteo", "osm_overpass"):
    ruta = p._ultimo(fuente, "*.gz")
    if ruta:
        print(ruta.relative_to(p.config.RAIZ), hashlib.sha256(ruta.read_bytes()).hexdigest())
print("piloto", p.config.TIENDA_PILOTO)
print("versiones", {p: version(p) for p in
      ("pandas", "pandera", "numpy", "pyarrow", "geopandas", "shapely", "pyproj", "pyogrio")})

'@ | & $py -B -
  if ($LASTEXITCODE -ne 0) { throw "diagnóstico $ref" }
 } finally { Pop-Location }
}
```

Las salidas comunes reales son `ventas_diarias` (684 filas),
`ventas_producto_mes` (575), `fiados_por_cliente` (40) y
`competencia_tienda_piloto` (0). Esta última la genera `main()` mediante
`geo.competencia()`. `oro()` devuelve seis tablas en el después. Los nombres
`resumen_diario`, `top_productos` y `clientes_frecuentes` no aparecen como
salidas en los dos SHA. Las tres tablas adicionales sí corresponden a
margen por producto, ventas por evento y ventas por día de semana.

La comparación histórica pasó para las cuatro salidas. Verifica por clave
columnas, tipos, nulos y valores de los CSV generados en cada corrida. Aplica
una tolerancia absoluta de `1e-8` únicamente a columnas flotantes para
admitir diferencias de representación. Competencia ofrece en esta
comparación evidencia de esquema y cardinalidad vacía. Su comportamiento
con filas se verifica además con una prueba sintética de radio y exclusión.

```powershell
$env:E3_ORO_ANTES = Join-Path $root '23db671/evidencia-calidad/oro'
$env:E3_ORO_DESPUES = Join-Path $root 'bcd64a2/evidencia-calidad/oro'
Copy-Item -LiteralPath tests/test_oro.py,tests/test_no_regresion.py -Destination "$root/bcd64a2/tests"
Push-Location "$root/bcd64a2"
try {
  & $ruff check . --no-cache
  & $py -B -m pytest -p no:cacheprovider -q
} finally { Pop-Location }
```

Resultado con las pruebas de Calidad sobre el árbol optimizado: Ruff limpio,
**33 pruebas pasaron**, incluidas las cuatro comparaciones históricas.
Pytest reportó 696 advertencias de la suite existente por
`Timestamp.dayofweek` en `ventas_demo.py`. Las cuatro comparaciones históricas
requieren configurar ambas rutas. Sin ellas, Pytest declara esas cuatro
pruebas omitidas. Las pruebas de contrato se ejecutan en el árbol con E3.

## Registro histórico del diagnóstico provisional

Medición del 30 de noviembre de 2026 sobre una copia aislada de
`23db6719142244a068c79203162462b856442a0e`. El equipo debía confirmar el
SHA y el conjunto de entradas de la comparativa definitiva. Esa confirmación
ya se recibió y el resultado vigente se muestra arriba.

| Indicador | Antes provisional | Antes confirmado | Después | Evidencia provisional |
|---|---:|---|---|---|
| Casos de Pandera | 0 | Pendiente | Pendiente | Conteo independiente de `failure_cases`. |
| Filas de ventas en cuarentena | 0 | Pendiente | Pendiente | Resultado de `plata_ventas()` en memoria. El CSV de cuarentena versionado en el SHA también tiene 0 filas. |
| Hallazgos de Ruff | 0 | Pendiente | Pendiente | JSON `[]`, salida 0, alcance `ruff check .` en el árbol archivado. |

La puerta recibió 137 867 filas y devolvió 137 867 en plata. Pandera registró
cero casos sin índice, cero índices distintos afectados y ningún caso por
regla. El diagnóstico terminó con código 0. La medición cubre la preparación
de la entrada y la puerta real de ventas del candidato. GeoPandas está ausente
en el entorno usado. Se cargaron el esquema y las funciones del archivo
versionado mediante su árbol sintáctico, para poder probar la puerta sin
importar la etapa geoespacial. La prueba no ejecuta `main()`.

- **Entrada:** `data/bronce/pos_demo/demo/tickets_demo.csv.gz`.
- **SHA-256 comprimido:** `437d97f6b04069091910229f4aa70c4c487044e835dc2d4ec8c9cccc4dc088aa`.
- **SHA-256 descomprimido:** `5f3bb5146ce4ae069cc532233a8e6f6bcdade82e815e7eea9fb06122bb92d5cb`, coincide con el metadato. `extractores/bronce.py` calcula el hash sobre el contenido antes de comprimir.
- **Entorno:** Windows 11 (`Windows-11-10.0.26300-SP0`), Python 3.15.2, pandas 3.1.1, NumPy 2.5.5, Pandera 0.36.0, Ruff 0.17.6 y PyArrow 26.0.1.

## Reproducción del diagnóstico

Ejecutar desde la raíz con PowerShell y un entorno existente en `.venv`.
Se crea un directorio temporal nuevo y se archiva el SHA exacto. La validación
diagnóstica cuenta los casos antes de que el código de puerta los agrupe y
después llama al validador original para obtener plata y cuarentena.

```powershell
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
$ruff = (Resolve-Path '.venv/Scripts/ruff.exe').Path
$sha = '23db6719142244a068c79203162462b856442a0e'
$aislado = Join-Path ([System.IO.Path]::GetTempPath()) ('abarrotespos-e3-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $aislado | Out-Null
$archivo = Join-Path $aislado 'fuente.tar'
$arbol = Join-Path $aislado 'fuente'
New-Item -ItemType Directory -Path $arbol | Out-Null
git archive --format=tar --output="$archivo" $sha
if ($LASTEXITCODE -ne 0) { throw 'git archive falló' }
tar -xf "$archivo" -C "$arbol"
if ($LASTEXITCODE -ne 0) { throw 'tar falló' }
Push-Location -LiteralPath $arbol
try {
  $hallazgos = & $ruff check . --output-format json --no-cache
  $codigoRuff = $LASTEXITCODE
  $diagnosticos = ConvertFrom-Json -InputObject ($hallazgos -join "`n")
  "Ruff: $(@($diagnosticos).Count) diagnósticos, salida $codigoRuff"
  $hallazgos
  @'
import ast
import csv
import gzip
import hashlib
import io
import json
import platform
import sys
from collections import Counter
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pandas as pd
import pandera.pandas as pa

# Cargar la puerta y su preparación del código del candidato, sin importar GeoPandas.
ruta_codigo = Path("pipeline/ejecutar.py")
codigo = ast.parse(ruta_codigo.read_text(encoding="utf-8"))
nombres = {"_meta", "validar", "plata_ventas"}
nodos = [
    nodo for nodo in codigo.body
    if (isinstance(nodo, ast.FunctionDef) and nodo.name in nombres)
    or (isinstance(nodo, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id == "ESQUEMA_VENTAS" for t in nodo.targets
    ))
]
contexto = dict(gzip=gzip, io=io, json=json, pd=pd, pa=pa)
exec(compile(ast.Module(body=nodos, type_ignores=[]), str(ruta_codigo), "exec"), contexto)
validar = contexto["validar"]
medicion = {}

def medir_validacion(df, esquema):
    try:
        esquema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as exc:
        casos = exc.failure_cases
        indices = casos["index"].dropna()
        medicion.update(
            casos_pandera=len(casos),
            casos_sin_indice=int(casos["index"].isna().sum()),
            indices_distintos=int(indices.nunique()),
            por_regla=dict(Counter(
                f"{fila.column}: {fila.check}" for fila in casos.itertuples()
            )),
        )
    else:
        medicion.update(casos_pandera=0, casos_sin_indice=0, indices_distintos=0, por_regla={})
    medicion["filas_entrada"] = len(df)
    return validar(df, esquema)

contexto["validar"] = medir_validacion
ruta = Path("data/bronce/pos_demo/demo/tickets_demo.csv.gz")
plata, cuarentena = contexto["plata_ventas"](ruta)
sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
with Path("data/cuarentena/ventas.csv").open(encoding="utf-8", newline="") as archivo:
    filas_csv = sum(1 for _ in csv.DictReader(archivo))
versiones = {}
for paquete in ("pandas", "numpy", "pandera", "ruff", "geopandas", "pyarrow"):
    try:
        versiones[paquete] = version(paquete)
    except PackageNotFoundError:
        versiones[paquete] = "ausente"
print(json.dumps(dict(
    medicion, plata=len(plata), cuarentena=len(cuarentena), cuarentena_csv=filas_csv,
    sha256=sha, sha256_meta=contexto["_meta"](ruta)["sha256"],
    python=platform.python_version(), plataforma=platform.platform(), paquetes=versiones,
), indent=2))
'@ | & $py -B -
  "Diagnóstico: salida $LASTEXITCODE"
} finally { Pop-Location }
$aislado
```

La comprobación adicional del hash descomprimido se hizo sobre el archivo de
la copia aislada con:

```powershell
& $py -B -c "import gzip,hashlib,sys; print(hashlib.sha256(gzip.open(sys.argv[1],'rb').read()).hexdigest())" (Join-Path $arbol 'data/bronce/pos_demo/demo/tickets_demo.csv.gz')
```

## Protocolo original de cierre de la comparativa

1. Confirmar los dos SHA, la entrada por fuente, sus hashes y las versiones de
   herramientas. Si cambia el candidato, repetir el antes en otra copia aislada.
2. Ejecutar la puerta de ambas revisiones con las mismas entradas. Para el
   después, ajustar el diagnóstico al punto de validación de la versión optimizada.
   Si se valida por bloques, conservar el número de bloque o el índice global
   para identificar filas, y reportar aparte los fallos estructurales.
3. Contar las filas rechazadas una vez por fila. Registrar los casos de
   Pandera por separado, incluidos los que carezcan de índice. Verificar el
   conteo de cuarentena con el reporte y con el archivo generado en la corrida
   aislada cuando esté disponible.
4. Ejecutar Ruff con la misma versión y alcance en ambos árboles. Guardar
   JSON, conteos y códigos de salida. Informar cambios de configuración o
   alcance junto con la diferencia de conteos.
5. Registrar los cambios absolutos y la mejora porcentual cuando el valor del
   antes sea distinto de cero. Con una base cero, informar el cambio absoluto.
   Los ceros con datos limpios se complementan con un caso sintético con
   defectos conocidos para comprobar la detección en ambas versiones.

El benchmark de Análisis en `60b5577` copia `filas_cuarentena` a
`errores_validacion`. Su CSV es evidencia histórica de cuarentena y el conteo
independiente de Pandera se obtiene con el diagnóstico anterior.
