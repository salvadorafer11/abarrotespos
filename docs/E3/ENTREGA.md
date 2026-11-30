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

# 2) Después de integrar la optimización de Julio (J3):
python -m laboratorio.benchmark_pipeline --version despues --replicas 10

# 3) Comparación estadística + gráfica:
python -m laboratorio.analisis_optimizacion
```

**Estado al momento de escribir esto:** la foto **"antes"** está medida (10 réplicas reales:
7.64 s ± 0.31, 35.0 MB, 0 en cuarentena). El instrumento está validado (no marca mejoras
falsas: antes vs. control dio p=0.465). Falta la foto **"después"**, que depende de que Julio
integre su optimización J3; con un comando se cierra.

---

## Requisitos para correr

- Python 3 con `pandas`, `scipy`, `numpy`, `pandera`, `geopandas`, `matplotlib` (ver `requirements.txt`).
- Los datos de bronce ya versionados en `data/bronce/` (demo semilla 42, clima y OSM).

## Declaración de uso de IA

Se usó asistencia de IA (Claude) para estructurar el instrumento de medición y el análisis
estadístico. Cada número de este documento sale de **correr los scripts sobre el repositorio**;
nada está inventado, y el autor puede reproducir y explicar cada paso en la defensa. Detalle por
integrante en `docs/relatoria-E3.md`.
