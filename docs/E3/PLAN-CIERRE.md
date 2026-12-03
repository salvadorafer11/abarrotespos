# Plan de cierre — del 30 de noviembre al 4 de diciembre

**Proyecto:** AbarrotesPOS · **Equipo:** Ángel (Análisis), Julio (Ing. de Datos), José Rey (Calidad)
**Meta de Ángel:** todo terminado el **miércoles 2 por la noche**, para llegar el jueves 3 a la
visita con el cliente sin pendientes y entregar el viernes 4 sin prisas.

---

## 1. Dónde estamos de verdad (30-nov, mediodía)

| Entregable de E3 | Estado | Quién |
|---|---|---|
| Optimización medida (antes vs. después) | ✅ **Hecho y medido** | Ángel |
| Capa oro | ✅ **Hecha** (7 tablas) — en `respaldo-e3` | respaldo |
| Dataset publicado + licencia | ✅ **Hecho** (CC BY 4.0, 1,295 filas) | respaldo |
| Datasheet | ✅ **Hecho** | respaldo |
| Ficha de entrega + relatoría | ✅ **Hechas** (faltan los párrafos de Julio y José Rey) | Ángel |
| Pruebas de la capa oro + no-regresión | ⬜ **Falta** | José Rey |
| Métricas de errores + ISO 25012 del dataset | ⬜ **Falta** | José Rey |
| Auditoría cruzada con otro equipo | ⬜ **Falta desde E2** | José Rey + Ángel |
| Etiqueta `e3` + formulario | ⬜ Al final | Ángel |

**Ramas en GitHub ahorita:**
- `main` — E2 integrado + capturas diarias del bot.
- `angel-analisis` — instrumento de medición, análisis, docs y prototipo. **Subida.**
- `respaldo-e3` — capa oro, optimización, dataset y datasheet. **Subida.**
- `julio-datos` — **8 commits de E2 sin unir** (tablero, sección Precios, informe del mes, PROFECO).
- `jose-calidad` — sin cambios desde E2.

> ⚠️ **Lo de Julio que está sin unir sí cuenta.** El PROFECO (J6) era tarea que se empujó a E3.
> Esos 8 commits hay que revisarlos y unirlos, no dejarlos ahí.

---

## 2. Resultado de la optimización (ya medido)

| Métrica | Antes | Después | Mejora |
|---|---|---|---|
| Tiempo | 1.437 ± 0.088 s | **0.458 ± 0.037 s** | **−68.1 %** (3.1x) |
| Memoria | 35.00 MB | **26.80 MB** | **−23.4 %** |
| Disco (plata) | 18.6 MB | **1.1 MB** | **−94 %** |

t pareada, **p < 0.0001**, IC 95 % [0.919, 1.039] s, d de Cohen 11.71.
Validación del instrumento (antes vs. control): **p = 0.534**, no significativo — no inventa mejoras.
**No-regresión:** las 4 tablas de oro que ya existían quedaron idénticas fila por fila.

---

## 3. Calendario

### 🔴 HOY lunes 30 — cerrar E3 (17:59)

| Hora | Quién | Qué |
|---|---|---|
| Ya | Ángel | ✅ Subir `angel-analisis` y `respaldo-e3` |
| Ahora | **Ángel** | Mandar a Julio: *revisa `respaldo-e3`, dime si lo tuyo lo reemplaza o lo complementa* |
| Ahora | **Julio** | Decir qué tiene. Si no tiene nada de E3, revisar el respaldo y **unir sus 8 commits** de E2 |
| ≤15:00 | **José Rey** | `tests/test_oro.py` + `tests/test_no_regresion.py` + `docs/calidad/metricas-E3.md` |
| 16:00 | Todos | Revisión: qué falta, qué se cae |
| 16:30 | Ángel | Unir todo a `main`, CI en verde |
| 17:00 | Ángel | Etiqueta `e3` + registrar enlace en el formulario |

**Plan B si a las 16:00 falta lo de José Rey:** se entrega sin las pruebas nuevas (son puntos de
Calidad, no de Ingeniería de Datos) y se agregan el martes para la entrega final del 4.

### 🟡 Martes 1 — tapar huecos

- **Ángel:** mandar mensaje a Elías para acordar la **auditoría cruzada** (lleva pendiente desde E2).
- **Ángel:** mandar a la dueña las **preguntas previas** (ver `docs/cliente/visita-preparacion.md`).
- **José Rey:** terminar ISO 25012 del dataset publicado y la auditoría.
- **Julio:** unir sus 8 commits, completar su parte de la relatoría.
- **Todos:** cada quien escribe su párrafo de la relatoría y su declaración de uso de IA.

### 🟢 Miércoles 2 — TODO TERMINADO (meta de Ángel)

- Ensayar la demo del prototipo **en voz alta**, con el celular, cronometrando. Dos veces.
- Dejar cargado el celular/tablet y el prototipo abierto y probado.
- Imprimir: guía de venta, ficha de visita, preguntas previas.
- Repositorio limpio: CI verde, nada sin unir, etiqueta lista.

### 🔵 Jueves 3 — visita a la tienda piloto

- Ir, hacer la entrevista y la demostración (ver `docs/cliente/visita-preparacion.md`).
- **Mismo día, en la noche:** vaciar la ficha de visita al repositorio, sin datos personales.

### ⚫ Viernes 4 — entrega final

- Integrar la evidencia de la visita.
- Etiqueta final + formulario. **Antes de mediodía**, no a las 11 de la noche.

---

## 4. Los tres bloqueos reales y su plan B

| Bloqueo | Riesgo | Plan B |
|---|---|---|
| **Julio no responde** | Se pierden sus 8 commits de E2 y su parte de la relatoría | Ya existe `respaldo-e3`. Sus commits los puede unir Ángel revisando que el CI quede verde |
| **José Rey no alcanza** | Faltan pruebas y métricas de Calidad | Entregar E3 sin ellas y completarlas para el 4. Son puntos de Calidad, no de Ing. de Datos |
| **Auditoría cruzada sin equipo** | Lleva pendiente **desde E2**, son 25 pts de Calidad | Acordar hoy o mañana con Elías. Si no hay equipo, auditar un repo público y documentar por qué |

---

## 5. Checklist de cierre (Ángel, antes de poner la etiqueta)

- [ ] Las ramas unidas a `main` y el CI en verde
- [ ] `docs/E3/optimizacion.md` con la tabla antes/después completa ✅
- [ ] `docs/E3/datasheet.md` sin "PENDIENTE" ✅
- [ ] `data/publicado/` con dataset + LICENSE + README ✅
- [ ] `docs/E3/ENTREGA.md` y `docs/relatoria-E3.md` con los párrafos de los tres
- [ ] Uso de IA declarado por los tres
- [ ] Nada de datos personales en el repo (ni transcripciones, ni nombres, ni teléfonos)
- [ ] `git tag -a e3 -m "Entrega E3: capa oro, optimizacion medida y dataset publicado"`
- [ ] `git push origin e3` y enlace registrado en el formulario
