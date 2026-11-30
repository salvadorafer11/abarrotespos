# E3 — Ficha de entrega

**Proyecto:** AbarrotesPOS · **Entrega:** E3 "Trusted Data Lab: Capa Oro, Optimización y Dataset Publicado"
**Materia que califica:** Ingeniería de Datos (profe Armando Gallardo Heredia) · 100 pts · 15 % de la Unidad 4
**Equipo:** Julio (Ingeniería de Datos), Ángel (Análisis Estadístico), José Rey (Calidad)
**Etiqueta:** `e3`

---

## Qué pide la rúbrica y dónde está

| # | Entregable de la rúbrica | Dónde quedó | Responsable |
|---|---|---|---|
| 1 | Optimización medida (antes vs. después: tiempo, memoria, errores) | `docs/E3/optimizacion.md` + `laboratorio/` | Ángel + Julio |
| 2 | Dataset limpio publicado con licencia abierta | `data/publicado/` (+ `LICENSE`, `README.md`) | Julio |
| 2 | Datasheet for Datasets | `docs/E3/datasheet.md` | Julio |
| 3 | Ficha de entrega | este archivo | Ángel |
| 3 | Relatoría de etapa | `docs/relatoria-E3.md` | Ángel |
| 4 | Etiqueta `e3` + enlace en el formulario | repositorio | Ángel |

---

## Parte de Análisis Estadístico (Ángel) — qué incluye y cómo se reproduce

| Archivo | Qué es |
|---|---|
| `laboratorio/benchmark_pipeline.py` | Instrumento de medición: corre el pipeline N veces y registra tiempo, memoria pico y errores |
| `laboratorio/analisis_optimizacion.py` | Prueba pareada (t / Wilcoxon), IC 95 %, % de mejora y d de Cohen; genera la gráfica |
| `laboratorio/experimento_E3.ipynb` | Cuaderno que corre y explica el análisis de principio a fin |
| `laboratorio/resultados/benchmark.csv` | Mediciones crudas (una fila por corrida, con su versión) |
| `laboratorio/resultados/comparativa_E3.png` | Gráfica antes/después (se genera con el "después") |
| `docs/E3/optimizacion.md` | La comparativa cuantitativa, con la prueba estadística |

**Reproducir desde cero:**

```bash
# 1) Foto base (ya corrida; vuelve a correrla si quieres):
python -m laboratorio.benchmark_pipeline --version antes --replicas 10

# 2) Foto después (pipeline optimizado, ya integrado):
python -m laboratorio.benchmark_pipeline --version despues --replicas 10

# 3) Comparación estadística + gráfica:
python -m laboratorio.analisis_optimizacion
```

**Resultado final (misma máquina, 10 réplicas pareadas):**

| Métrica | Antes | Después | Cambio | Prueba |
|---|---|---|---|---|
| Tiempo | 1.437 s ± 0.088 | 0.458 s ± 0.037 | −68.1 % (3.1x) | t pareada, p < 0.0001, IC95 [0.919, 1.039] s |
| Memoria pico | 35.00 MB | 26.80 MB | −23.4 % | diferencia determinista (8.2 MB en todas las réplicas) |
| Disco (plata) | 18.6 MB | 1.1 MB | −94 % | — |
| Errores (cuarentena) | 0 | 0 | sin cambio | — |

El instrumento está validado: antes vs. control (dos corridas sin optimizar) dio p = 0.534, o sea
no marca mejoras falsas. La primera línea base (7.64 s) se descartó porque `tracemalloc` inflaba el
tiempo 6.1x; ver defecto 2 en la relatoría.

**No-regresión (Calidad):** las 4 tablas oro que ya existían (`ventas_diarias`,
`ventas_producto_mes`, `fiados_por_cliente`, `competencia_tienda_piloto`) salen iguales entre
`23db671` (antes) y la versión integrada (tolerancia 1e-8 en decimales). Se corre con:

```bash
E3_ORO_ANTES=<oro de 23db671> E3_ORO_DESPUES=<oro integrado> python -m pytest tests/test_no_regresion.py
```

**Suite completa en la versión integrada:** 61 pruebas aprobadas, 4 omitidas en CI (las de
no-regresión, que necesitan las dos carpetas), ruff limpio. Con las carpetas: 14/14 aprobadas.

---

## Requisitos para correr

- Python 3 con `pandas`, `scipy`, `numpy`, `pandera`, `geopandas`, `matplotlib` (ver `requirements.txt`).
- Los datos de bronce ya versionados en `data/bronce/` (demo semilla 42, clima y OSM).

## Declaración de uso de IA

Se usó asistencia de IA (Claude) para estructurar el instrumento de medición y el análisis
estadístico. Cada número de este documento sale de **correr los scripts sobre el repositorio**;
nada está inventado, y el autor puede reproducir y explicar cada paso en la defensa. Detalle por
integrante en `docs/relatoria-E3.md`.
