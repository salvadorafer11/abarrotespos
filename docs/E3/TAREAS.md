# E3 · Tareas por integrante — "Trusted Data Lab: Capa Oro, Optimización y Dataset Publicado"

**Materia que califica esta entrega:** Ingeniería de Datos (profe Armando Gallardo Heredia) · 100 pts · 15 % de la Unidad 4
**Cierre de plataforma:** hoy **lunes 30-nov, 17:59**
**Límite del equipo:** todo en `main` a las **16:30**; Ángel pone la etiqueta `e3` a las **17:00** y registra el enlace en el formulario oficial.
**El proyecto completo (las 3 materias) cierra el viernes 4-dic.** Meta interna: terminar todo el **martes 1-dic**.

---

## Lo que pide la rúbrica (textual)

1. **Optimización Medida del Pipeline** — comparativa cuantitativa de *antes vs. después* en tiempo de ejecución, uso de memoria y reducción de errores.
2. **Publicación de Dataset y Datasheet** (`docs/E3/datasheet.md`) — dataset limpio publicado con licencia abierta + ficha técnica estandarizada (*Datasheet for Datasets*): motivación, composición, proceso de recolección, preprocesamiento, casos de uso recomendados y no recomendados.
3. **Ficha de entrega** (`docs/E3/ENTREGA.md`) y **relatoría de etapa** (`docs/relatoria-E3.md`).
4. Etiqueta `e3` en el repositorio y enlace registrado en el formulario.

---

## Reglas para trabajar en paralelo SIN pisarnos

Esto es lo que evita que se rompa el repo. Son cinco reglas, no hay más:

1. **Cada quien en su rama.** `julio-datos`, `jose-calidad`, `angel-analisis`. Nadie commitea directo a `main`.
2. **Cada quien toca SOLO los archivos de su tabla.** Si necesitas cambiar un archivo que no es tuyo, lo pides en el grupo y lo hace su dueño. Esta es la regla que más conflictos evita.
3. **Antes de empezar el día y antes de cada Pull Request:**
   ```bash
   git checkout main && git pull origin main
   git checkout tu-rama && git merge main
   ```
   Así traes lo de los demás antes de que haya choque.
4. **Antes de abrir PR:** `ruff check .` y `python -m pytest -q` en verde. Si el CI sale rojo, no se une.
5. **Anota tu tiempo** en `calidad/tiempo-<nombre>.csv` y cada error que corrijas en `calidad/defectos-<nombre>.csv`. **Si usas IA, lo declaras en la relatoría**: qué herramienta y para qué. Lo que no puedas explicar en la defensa no cuenta.

**Cero datos personales.** Nada de nombres, teléfonos o correos de personas reales en el repo.

### Orden de entrada a `main` (para que no choquen)

| Hora | Quién | Qué sube |
|---|---|---|
| 09:00 | Julio | **Contrato de la capa oro** (solo el archivo con los nombres de columna) — desbloquea a José Rey |
| 12:00 | Julio | Capa oro + pipeline optimizado |
| 13:00 | Ángel | Medición "después" + comparativa |
| 15:00 | José Rey | Pruebas y métricas de calidad |
| 16:30 | Todos | Cierre, Ángel integra |
| 17:00 | Ángel | Etiqueta `e3` + formulario |

**Revisiones en el grupo: 10:00, 13:00 y 16:00.** Cada quien manda qué lleva y qué le falta. Si algo se atora, se dice en la revisión, no a las 17:00.

---

## Julio · Ingeniería de Datos — es tu materia, llevas el peso de esta entrega

> **Puedes empezar de inmediato. No dependes de nadie.**

| # | Tarea | Archivo | Listo cuando |
|---|---|---|---|
| **J1** | **Contrato de la capa oro** — nada más la lista de tablas y columnas que vas a generar, en una tabla de markdown. Súbelo a `main` temprano para que José Rey pueda escribir las pruebas en paralelo | `docs/E3/contrato-oro.md` | Está en `main` antes de las 09:00 |
| **J2** | **Capa Oro completa** — tablas agregadas listas para negocio, una por pregunta: ventas por día, ventas por producto, margen por producto, rotación de inventario, efecto de evento/clima, competencia a 500 m | `pipeline/oro.py` (nuevo) + `data/oro/*.parquet` | `python -m pipeline.ejecutar` deja las 6 tablas en `data/oro/` |
| **J3** | **Optimización del pipeline.** Las cuatro que más rinden y son fáciles de defender: (a) guardar plata y oro en **Parquet + compresión snappy** en vez de CSV; (b) convertir `producto`, `categoria`, `forma_pago`, `evento` a **dtype `category`**; (c) leer bronce **por bloques** (`chunksize`) en vez de cargar los 18 MB de golpe; (d) sustituir cualquier `for` / `.apply()` sobre renglones por **operaciones vectorizadas** de pandas | `pipeline/ejecutar.py` | El pipeline corre más rápido y gasta menos memoria, y el resultado numérico es **idéntico** al de antes |
| **J4** | **Dataset publicado con licencia abierta** — saca el dataset limpio y anonimizado de la capa oro a `data/publicado/`, con su `LICENSE` (recomendado: **CC BY 4.0**) y un `README.md` corto de cómo usarlo | `data/publicado/` | Un tercero puede descargarlo y entenderlo sin preguntarnos nada |
| **J5** | **Datasheet for Datasets** — la ficha técnica. Las 5 secciones que pide el profe: **motivación** (para qué se creó y quién lo financió), **composición** (cuántas filas, qué representa cada una, si hay datos sensibles), **proceso de recolección** (de dónde salió cada fuente, con qué permiso, en qué fechas), **preprocesamiento** (qué se limpió, qué se tiró y por qué), **casos de uso recomendados y NO recomendados** | `docs/E3/datasheet.md` | Ninguna sección dice "PENDIENTE" y el apartado de "no recomendados" dice explícitamente que los tickets son sintéticos |

**Ojo con J5:** el dataset tiene ventas simuladas (`pos_demo`, semilla 42). Eso **se declara** en composición y en "usos no recomendados". Si lo ocultas y el profe lo descubre, se cae la entrega. Si lo declaras bien, suma.

---

## Ángel · Análisis Estadístico — mediciones y comparativa

> **Empieza con A1 YA, antes de que Julio suba nada.** Necesitas la foto del "antes" tomada con el código actual.

| # | Tarea | Archivo | Listo cuando |
|---|---|---|---|
| **A1** | **Medir el "ANTES"** — script que corre el pipeline N veces y registra por corrida: tiempo (`time.perf_counter`), memoria pico (`tracemalloc.get_traced_memory`), filas en cuarentena y errores de validación. Córrelo **con el código de hoy**, guarda el CSV y márcalo `version=antes` | `laboratorio/benchmark_pipeline.py` (nuevo) + `laboratorio/resultados/benchmark_antes.csv` | 10 corridas guardadas antes de que Julio toque el pipeline |
| **A2** | **Medir el "DESPUÉS"** — el mismo script, mismas 10 corridas, en la misma máquina, después de que Julio integre J3 | `laboratorio/resultados/benchmark_despues.csv` | 10 corridas con `version=despues` |
| **A3** | **Prueba estadística de la mejora** — aquí es donde entra tu materia y lo que te distingue: **t pareada** (o Wilcoxon si no pasa normalidad) sobre los tiempos, intervalo de confianza al 95 % de la diferencia, y el **% de mejora** con su margen de error. No basta decir "bajó de 40 s a 25 s": hay que decir si la diferencia es estadísticamente significativa | `laboratorio/experimento_E3.ipynb` | Corre de principio a fin y da un p-valor y un IC |
| **A4** | **Comparativa cuantitativa** — el entregable 1 de la rúbrica. Tabla antes/después con las 3 métricas (tiempo, memoria, errores), gráfica de barras comparativa y el párrafo que explica **qué cambio causó qué mejora** | `docs/E3/optimizacion.md` | La tabla tiene números reales, no estimados |
| **A5** | **Ficha de entrega** — qué se entrega, dónde está cada cosa, cómo se reproduce | `docs/E3/ENTREGA.md` | Un profe puede seguirla sin preguntarte |
| **A6** | **Relatoría de etapa** (con lo que manden Julio y José Rey) y **etiqueta `e3`** | `docs/relatoria-E3.md` | Las 6 preguntas contestadas con fechas y números, y la declaración de uso de IA |

**Truco para A1/A2:** mide en la **misma máquina, sin nada más abierto** y con las mismas 10 réplicas. Si mides el "antes" en tu laptop y el "después" en la de Julio, la comparación no vale y el profe lo va a cachar. Es exactamente el problema de bloqueo que ya trabajaste en E2.

---

## José Rey · Calidad — evidencia de que la optimización no rompió nada

> **A las 09:00 ya tienes el contrato de Julio (J1). Con eso escribes las pruebas sin esperar la capa oro terminada.**

| # | Tarea | Archivo | Listo cuando |
|---|---|---|---|
| **R1** | **Pruebas de la capa oro** — una prueba por tabla del contrato: que existe, que tiene las columnas pactadas, que no tiene nulos donde no debe, que los totales cuadran con la capa plata | `tests/test_oro.py` (nuevo) | 6 pruebas nuevas en verde en el CI |
| **R2** | **Prueba de no-regresión** — la más importante de E3: que el pipeline optimizado da **exactamente el mismo resultado** que el de antes. Guarda un hash o un resumen (`.describe()`) de las tablas de oro antes de la optimización y compara después | `tests/test_no_regresion.py` (nuevo) | La prueba falla si Julio cambia un número sin querer |
| **R3** | **Reducción de errores medida** — el tercer eje de la comparativa. Cuenta filas en cuarentena, fallos de validación Pandera y hallazgos de `ruff`, antes y después. Es un número, no una opinión | `docs/calidad/metricas-E3.md` | Tabla antes/después con los 3 conteos |
| **R4** | **ISO/IEC 25012 sobre el dataset publicado** — ya mediste la capa oro en E2; ahora aplícalo al dataset que se publica para terceros: exactitud, completitud, consistencia, credibilidad, actualidad, accesibilidad y conformidad | `docs/calidad/iso25012-dataset.md` | Cada fila con su número sacado de `data/publicado/` |
| **R5** | **Auditoría cruzada E3** del equipo asignado, con hallazgos crítico / mayor / menor, evidencia y recomendación | `docs/calidad/auditoria-cruzada-E3.md` | Al menos 6 hallazgos con evidencia |

**Tip para Codex/ChatGPT:** dale este archivo, el `README.md` y `docs/E3/contrato-oro.md`, y pídele que te ayude a **medir**, no a inventar. Cada número tiene que salir de correr un comando sobre el repo. Si no lo puedes reproducir en la defensa, no lo pongas.

---

## Dependencias (quién espera a quién)

```
Julio J1 (contrato, 09:00) ──────┬──> José Rey R1, R2  (puede empezar 09:00)
                                 │
Ángel A1 (antes) ── empieza YA ──┤
                                 │
Julio J2+J3 (oro + optimización) ─┴──> Ángel A2, A3, A4 ──> Ángel A6 (relatoría + tag)
                                  └──> José Rey R3, R4
Julio J4, J5 (dataset + datasheet) ── independiente, en paralelo
```

**Lo único que bloquea de verdad es J3.** Si Julio se atora con la optimización, el plan B es hacer **solo** el cambio de CSV a Parquet y el dtype `category`: con esas dos ya hay mejora medible en tiempo y memoria, y se entrega.

---

## Checklist de cierre (Ángel, 16:30)

- [ ] Las tres ramas unidas a `main` y el CI en verde
- [ ] `docs/E3/optimizacion.md` con la tabla antes/después completa
- [ ] `docs/E3/datasheet.md` sin "PENDIENTE"
- [ ] `data/publicado/` con dataset + LICENSE + README
- [ ] `docs/E3/ENTREGA.md` y `docs/relatoria-E3.md` listos
- [ ] Uso de IA declarado por los tres
- [ ] `git tag -a e3 -m "Entrega E3: capa oro, optimizacion medida y dataset publicado"` y `git push origin e3`
- [ ] Enlace registrado en el formulario oficial
