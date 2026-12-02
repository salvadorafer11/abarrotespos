# Optimización medida del pipeline — comparativa antes vs. después

**Entrega E3 · Ingeniería de Datos** · medición y análisis: Ángel (Análisis Estadístico)
Instrumento: `laboratorio/benchmark_pipeline.py` · Análisis: `laboratorio/analisis_optimizacion.py` · Cuaderno: `laboratorio/experimento_E3.ipynb`

---

## Resumen en una línea

El pipeline optimizado corre **68.1 % más rápido** (1.437 s → 0.458 s, **3.1x**) y usa
**23.4 % menos memoria** (35.0 MB → 26.8 MB), con la mejora **estadísticamente significativa**
(t pareada, p < 0.0001) y **sin cambiar ni un solo número** de las tablas de salida.

---

## 1. Qué se midió y cómo

| Métrica | Cómo se mide | Herramienta |
|---|---|---|
| Tiempo de ejecución | segundos de reloj de una corrida completa | `time.perf_counter` |
| Memoria pico | asignaciones máximas de Python | `tracemalloc` (reset por réplica) |
| Errores | filas que la puerta de calidad manda a cuarentena | reporte de `pipeline.ejecutar` |

**Diseño de la medición.** 10 réplicas por versión, en la **misma máquina**, con una corrida
de calentamiento descartada y el recolector de basura apagado durante el cronómetro. La
memoria se mide en 3 réplicas porque resultó **determinista** (desviación 0.00 MB).

### ⚠️ Defecto encontrado y corregido en el propio instrumento

La primera versión del benchmark medía **tiempo y memoria en la misma corrida**. Al perfilar
por etapas, las partes sumaban 1.54 s pero el total reportado era 7.64 s. La causa: `tracemalloc`
rastrea cada asignación de memoria y **eso infla el tiempo 6.1x** (medido: 1.56 s reales →
9.49 s con el rastreador encendido). Se estaba cronometrando al medidor, no al pipeline.

**Corrección:** cada réplica hace ahora **dos corridas** — una cronometrada con el rastreador
apagado, y otra con el rastreador encendido solo para la memoria. Todas las cifras de este
documento salen del instrumento ya corregido.

---

## 2. Comparativa cuantitativa

| Métrica | Antes | Después | Diferencia | % mejora |
|---|---|---|---|---|
| **Tiempo** (s) | 1.437 ± 0.088 | **0.458 ± 0.037** | −0.979 s | **−68.1 %** |
| **Memoria pico** (MB) | 35.00 ± 0.00 | **26.80 ± 0.00** | −8.20 MB | **−23.4 %** |
| **Errores** (cuarentena) | 0 | 0 | 0 | sin cambio |
| *Disco (plata)* | *18.6 MB* | ***1.1 MB*** | *−17.5 MB* | ***−94 %*** |

10 réplicas por versión · máquina `nube-claude` · 137,867 filas de ticket en plata.
Datos crudos: `laboratorio/resultados/benchmark.csv` · Gráfica: `comparativa_E3.png`

---

## 3. Prueba estadística de la mejora

No basta con que baje el promedio: hay que probar que no es ruido de una corrida con suerte.
Se usa una **prueba pareada** (cada réplica "antes" contra su réplica "después"), eligiendo la
prueba según la **normalidad de las diferencias** (Shapiro-Wilk).

| Métrica | Prueba usada | p-valor | IC 95 % de la diferencia | d de Cohen | ¿Significativo? |
|---|---|---|---|---|---|
| Tiempo | **t pareada** | **< 0.0001** | **[0.919, 1.039] s** | **11.71** | **Sí** |
| Memoria | determinista (sin varianza) | — | [8.20, 8.20] MB | no aplica | **Sí, exacto** |

**Cómo se lee.** El IC 95 % de la diferencia en tiempo es **[0.919, 1.039] segundos**: no cruza
el cero ni por asomo, así que con 95 % de confianza la mejora real está entre 0.92 y 1.04 s por
corrida. La **d de Cohen de 11.71** es un efecto enorme (0.8 ya se considera grande).

En memoria, las 3 réplicas dieron **exactamente** 35.00 MB antes y 26.80 MB después. Al no
haber varianza, una prueba de hipótesis no aplica —y reportar Wilcoxon daría p=1.0, que se
leería al revés—, así que se reporta como **medición determinista**: la diferencia de 8.20 MB
no es una estimación, es el valor exacto y repetible.

---

## 4. Validación del instrumento

Antes de confiar en el resultado se comprobó que el medidor **no inventa mejoras**: se corrió
el pipeline **sin optimizar dos veces** (`antes` vs `control`, 10 réplicas cada una).

| Métrica | antes | control | p-valor | ¿Significativo? |
|---|---|---|---|---|
| Tiempo (s) | 1.437 ± 0.088 | 1.459 ± 0.086 | **0.534** | **No** ✓ |
| Memoria (MB) | 35.00 | 35.00 | 1.000 | **No** ✓ |

El instrumento **no detectó diferencia donde no la hay**. Eso le da credibilidad al p < 0.0001
que sí marcó contra la versión optimizada. Evidencia: `resumen_validacion-instrumento.json`.

---

## 5. Qué cambio causó qué mejora

Cada optimización se midió **por separado** antes de integrarla, para poder atribuir la ganancia:

| # | Cambio | Métrica | Antes | Después | Ganancia |
|---|---|---|---|---|---|
| 1 | Plata de ventas en **Parquet + `category`** en vez de CSV | tiempo de escritura | 0.612 s | **0.043 s** | **14x** |
| | | tamaño en disco | 18.6 MB | **1.1 MB** | **17x** |
| 2 | **Vectorizar** el cálculo de `venta_fiado` | agregaciones de oro | 0.508 s | **0.046 s** | **11x** |
| 3 | Leer bronce con **motor `pyarrow`** | lectura + validación | 0.201 s | **0.054 s** | **3.7x** |
| 4 | dtype **`category`** en columnas de texto repetido | memoria del DataFrame | 29.3 MB | **9.8 MB** | **3x** |

**Dónde estaba el cuello de botella.** Perfilando por etapas: escribir la plata se llevaba el
**38.9 %** del tiempo, las agregaciones el **29.0 %** y la lectura el **22.9 %**. Por eso se
atacaron esas tres y no otras: optimizar lo demás (clima, OSM, geo) habría movido menos del 9 %.

**El caso más caro era el más invisible.** `venta_fiado` se calculaba con un `lambda` por grupo
que hacía un `.loc` sobre el DataFrame completo en cada iteración — cuadrático en la práctica.
Se sustituyó por una columna auxiliar vectorizada que se suma como cualquier otra. Mismo
resultado, 11x más rápido.

---

## 6. La optimización no rompió nada

Se corrieron las dos versiones y se compararon las tablas de la capa oro **fila por fila**:

| Tabla | Filas | ¿Idéntica? |
|---|---:|---|
| `ventas_diarias` | 684 | **Sí** |
| `ventas_producto_mes` | 575 | **Sí** |
| `fiados_por_cliente` | 40 | **Sí** |
| `competencia_tienda_piloto` | 0 | **Sí** |

Además las 11 pruebas del repositorio siguen en verde y `ruff` pasa limpio.
*(La prueba de no-regresión automatizada es la tarea R2 de Calidad.)*

---

## 7. El eje de "errores"

Con los datos de demo (semilla 42, limpios por construcción) la cuarentena es **0 en las dos
versiones**: la optimización no podía mover ese eje, y reportar otra cosa sería inventar. La
**reducción de errores del proyecto** se mide en Calidad (R3: fallos de Pandera y hallazgos de
`ruff`). Cuando entren **ventas reales del cliente** (`pos_cliente`), este mismo instrumento
capturará la cuarentena real sin cambiarle una línea.

---

## Cómo reproducir todo (con las dos versiones de verdad)

`--version` solo pone la etiqueta en el CSV. El código que se mide es el que está en la carpeta
donde corres el comando. Por eso cada versión se mide en **su propia copia** del repositorio
(auditoría cruzada, hallazgo 3):

| Versión | Commit | Qué tiene |
|---|---|---|
| antes | `23db671` | Pipeline base: plata en CSV, sin `category`, `venta_fiado` con lambda por grupo |
| después | `bcd64a2` | Parquet + snappy, `category`, motor `pyarrow`, `venta_fiado` vectorizado |

```bash
git worktree add ../abarrotes-antes   23db671
git worktree add ../abarrotes-despues bcd64a2
cp laboratorio/benchmark_pipeline.py ../abarrotes-antes/laboratorio/    # mismo instrumento
cp laboratorio/benchmark_pipeline.py ../abarrotes-despues/laboratorio/
(cd ../abarrotes-antes   && python -m laboratorio.benchmark_pipeline --version antes   --replicas 10)
(cd ../abarrotes-despues && python -m laboratorio.benchmark_pipeline --version despues --replicas 10)
# junta los dos benchmark.csv en laboratorio/resultados/ y luego:
python -m laboratorio.analisis_optimizacion                                # prueba pareada + gráfica
```

Cada renglón de `benchmark.csv` guarda ahora el **commit medido** y las versiones de Python,
pandas y pyarrow, así se puede comprobar qué código y qué dependencias produjeron cada
número. Las mediciones de la tabla de arriba se tomaron en la misma máquina, con Python 3.13, pandas 3.0 y
pyarrow 26. La no regresión entre esos dos commits se comprueba en el CI (paso
"No regresion contra la base 23db671").
