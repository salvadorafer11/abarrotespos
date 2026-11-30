# Optimización medida del pipeline — comparativa antes vs. después

**Entrega E3 · Ingeniería de Datos** · parte de Análisis Estadístico (Ángel)
Mediciones: `laboratorio/benchmark_pipeline.py` · Análisis: `laboratorio/analisis_optimizacion.py` · Cuaderno: `laboratorio/experimento_E3.ipynb`

> **Estado:** la columna **ANTES** ya está medida (real, 10 réplicas). La columna **DESPUÉS**
> se llena en un comando cuando Julio integre su optimización J3 (ver "Cómo se cierra" abajo).

---

## 1. Qué se midió y cómo

El pipeline completo (bronce → puerta de calidad → plata → oro con linaje) se corre varias
veces y en cada corrida se registran las **tres métricas que pide la rúbrica**:

| Métrica | Cómo se mide | Herramienta |
|---|---|---|
| Tiempo de ejecución | segundos de reloj de una corrida completa | `time.perf_counter` |
| Memoria pico | asignaciones máximas de Python en la corrida | `tracemalloc` (reset por réplica) |
| Errores | filas que la puerta de calidad manda a cuarentena | reporte de `pipeline.ejecutar` |

**Control de la medición.** Las dos versiones se miden en la **misma máquina**, con las
**mismas 10 réplicas**, una corrida de calentamiento que se descarta, y el recolector de basura
apagado durante el cronómetro. Medir en máquinas distintas invalidaría la comparación: es el
mismo cuidado de *bloqueo* del experimento factorial de E2.

---

## 2. Comparativa cuantitativa

| Métrica | Antes (base) | Después (optimizado) | Diferencia | % mejora |
|---|---|---|---|---|
| **Tiempo** (s) | **7.64 ± 0.31** | _pendiente J3_ | — | — |
| **Memoria pico** (MB) | **35.0 ± 0.0** | _pendiente J3_ | — | — |
| **Errores** (filas en cuarentena) | **0** | _pendiente J3_ | — | — |

Base medida el 30-nov-2026, máquina `nube-claude`, 10 réplicas, sobre 137,867 filas de ticket
en plata (demo semilla 42). Tiempo: min 7.33 s, max 8.35 s.

> Gráfica: `laboratorio/resultados/comparativa_E3.png` (se genera con el "después").

---

## 3. Prueba estadística de la mejora

No basta con que el promedio baje; hay que probar que la diferencia **no es ruido de una
corrida con suerte**. Por eso se usa una **prueba pareada** (cada réplica "antes" contra su
réplica "después"), tras revisar la **normalidad de las diferencias** con Shapiro-Wilk:

- Si las diferencias son normales → **t pareada**.
- Si no lo son → **Wilcoxon** (rangos con signo).

Se reporta el **p-valor**, el **intervalo de confianza al 95 %** de la diferencia media y la
**d de Cohen** (tamaño del efecto). Criterio: la mejora cuenta como real si **p < 0.05** y el
**IC 95 % no cruza el 0**.

**Resultado (se llena con el "después"):**
> El pipeline optimizado es más rápido en **___ %** (prueba pareada, p = ___, IC 95 %
> [___, ___] s) y usa **___ %** menos memoria (p = ___). La mejora es / no es significativa.

---

## 4. Validación del instrumento (hecha hoy)

Antes de medir la optimización, se comprobó que el medidor **no inventa mejoras**: se corrió
el pipeline sin optimizar **dos veces** (`antes` vs `control`, 10 réplicas cada una) y la prueba
pareada dio:

| Métrica | antes | control | p-valor | ¿Significativo? |
|---|---|---|---|---|
| Tiempo (s) | 7.64 ± 0.31 | 7.73 ± 0.31 | **0.465** | No |
| Memoria (MB) | 35.0 | 35.0 | 0.25 | No |

Como era de esperarse, **no detectó diferencia** entre dos tandas del mismo código. Eso le da
credibilidad a lo que marque contra la versión de Julio: si sale significativo, es porque de
verdad cambió. Evidencia: `resumen_validacion-instrumento.json` y `comparativa_validacion-instrumento.png`.

---

## 5. Qué cambio causó qué mejora

*(Se escribe con los números reales; esto es lo que esperamos de cada cambio de Julio J3.)*

| Cambio en el pipeline | Métrica que mueve | Por qué |
|---|---|---|
| Plata y oro en **Parquet + snappy** (en vez de CSV) | tiempo y memoria | columnar y comprimido: menos I/O y menos bytes en RAM |
| `producto`, `categoria`, `forma_pago`, `evento` como **`category`** | memoria | guarda códigos enteros, no la cadena repetida 137 mil veces |
| Leer bronce por **bloques** (`chunksize`) | memoria pico | no carga los 18 MB de un jalón |
| Quitar `for`/`.apply()` por **vectorización** | tiempo | pandas en C en vez de bucle de Python |

---

## 6. El eje de "errores"

Con los datos de demo (semilla 42, limpios) la cuarentena es **0 en las dos versiones**, así
que el eje de errores se reporta pero no varía por la optimización. La **reducción de errores
del proyecto** la mide Calidad (José Rey, R3: fallos de Pandera y hallazgos de `ruff`). Cuando
entren **ventas reales del cliente** (`pos_cliente`), este mismo benchmark capturará la
cuarentena real sin tocar nada.

---

## Cómo se cierra esta comparativa

En cuanto Julio integre J3 a `main`, en la misma máquina:

```bash
git checkout angel-analisis && git merge main          # traer la optimización de Julio
python -m laboratorio.benchmark_pipeline --version despues --replicas 10
python -m laboratorio.analisis_optimizacion            # antes vs después
```

Eso regenera `resumen_optimizacion.json` y `comparativa_E3.png`, y con esos números se llenan
las secciones 2, 3 y 5 de este documento.
