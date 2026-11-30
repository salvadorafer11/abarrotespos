# Relatoría de etapa — E3

**Proyecto:** AbarrotesPOS · **Entrega:** E3 (Capa Oro, Optimización y Dataset Publicado)
**Fecha:** 30 de noviembre de 2026 · **Equipo:** Julio (Ing. de Datos), Ángel (Análisis), José Rey (Calidad)

> Cada integrante completa su columna antes del cierre. Lo de Análisis (Ángel) ya está escrito;
> Julio y José Rey agregan lo suyo en las secciones marcadas.

---

## 1. ¿Qué se propuso para esta etapa?

Optimizar el pipeline de datos de forma **medible** (demostrar la mejora con números, no de
palabra), publicar el **dataset curado con licencia abierta** y su **datasheet** para que un
tercero lo pueda usar, y cerrar con la **prueba de que la optimización no rompió** el resultado.

## 2. ¿Qué se hizo?

**Análisis Estadístico (Ángel).**
- Construí el instrumento de medición (`benchmark_pipeline.py`): corre el pipeline completo N
  veces y registra tiempo (reloj), memoria pico (`tracemalloc`) y errores (cuarentena).
- Medí la **foto base ("antes")** con 10 réplicas: **7.64 s ± 0.31**, **35.0 MB**, **0 en cuarentena**,
  sobre 137,867 filas en plata.
- Armé el análisis (`analisis_optimizacion.py`): prueba de normalidad (Shapiro), **prueba pareada**
  (t o Wilcoxon según el caso), **IC 95 %**, % de mejora y **d de Cohen**, más la gráfica comparativa.
- **Validé el instrumento**: corrí el pipeline sin optimizar dos veces (antes vs. control) y la
  prueba dio p=0.465 (tiempo) — o sea, **no marca mejoras falsas**.
- Dejé el cuaderno `experimento_E3.ipynb` que corre y explica todo, y la comparativa en
  `docs/E3/optimizacion.md`.

**Ingeniería de Datos (Julio).** _(Julio completa: capa oro, optimización J3, dataset publicado, datasheet.)_

**Calidad (José Rey).** _(José Rey completa: pruebas de la capa oro, prueba de no-regresión, métricas de errores, ISO 25012 del dataset, auditoría cruzada.)_

## 3. ¿Qué decisiones se tomaron y por qué?

- **Medir con réplicas y prueba pareada**, no una sola corrida: una corrida puede salir rápida o
  lenta por el sistema operativo; con 10 réplicas pareadas se separa la mejora real del ruido.
- **Misma máquina para las dos versiones**: para no mezclar el efecto de la optimización con el
  efecto de medir en una compu más potente (bloqueo, como en E2).
- **Declarar que la demo es sintética** en el datasheet: es más honesto y lo pide la sección de
  "usos no recomendados"; esconderlo tumbaría la entrega.

## 4. ¿Qué defectos se encontraron y cómo se corrigieron?

_(Cada quien anota los suyos en `calidad/defectos-<nombre>.csv`.)_
- Ángel: la memoria pico medía acumulado entre corridas; se corrigió con `tracemalloc.reset_peak()`
  por réplica para que cada medición fuera independiente.

## 5. ¿Qué se aprendió?

- Una optimización **no se presume, se prueba**: con intervalo de confianza y p-valor.
- Validar el propio instrumento (que no marque mejoras donde no las hay) le da credibilidad al
  resultado frente a quien lo revise.

## 6. Declaración de uso de IA

| Integrante | Herramienta | Para qué |
|---|---|---|
| Ángel | Claude | Estructurar el instrumento de medición y el análisis estadístico (benchmark, prueba pareada, IC, gráfica) y redactar los documentos. Todos los números salen de correr los scripts; el autor reproduce y explica cada paso. |
| Julio | _(completar)_ | |
| José Rey | _(completar: ChatGPT/Codex, para qué)_ | |

Regla del equipo: lo que no se pueda explicar en la defensa, no cuenta.
