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
- **Perfilé el pipeline por etapas** para saber dónde atacar: escribir la plata se llevaba el
  38.9 % del tiempo, las agregaciones el 29.0 % y la lectura el 22.9 %.
- Medí la **foto base ("antes")** con 10 réplicas: **1.437 s ± 0.088**, **35.00 MB**, **0 en
  cuarentena**, sobre 137,867 filas en plata; y la **"después"**: **0.458 s ± 0.037**, **26.80 MB**.
- Armé el análisis (`analisis_optimizacion.py`): prueba de normalidad (Shapiro), **prueba pareada**
  (t o Wilcoxon según el caso), **IC 95 %**, % de mejora y **d de Cohen**, más la gráfica comparativa.
  Resultado: **−68.1 % en tiempo** (t pareada, p < 0.0001, IC 95 % [0.919, 1.039] s, d = 11.71) y
  **−23.4 % en memoria**.
- **Validé el instrumento**: corrí el pipeline sin optimizar dos veces (antes vs. control) y la
  prueba dio **p = 0.534** en tiempo — o sea, **no marca mejoras falsas**.
- Dejé el cuaderno `experimento_E3.ipynb` que corre y explica todo, y la comparativa en
  `docs/E3/optimizacion.md`.

**Ingeniería de Datos (Julio).** _(Julio completa lo suyo.)_ Como respaldo, ante el riesgo de no
llegar a la hora de entrega, se preparó en la rama `respaldo-e3` una versión con la capa oro
ampliada a 7 tablas, las 4 optimizaciones medidas, el dataset publicado bajo CC BY 4.0 y su
datasheet. Si Julio entrega lo suyo, se usa lo de él y el respaldo se descarta.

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
- **Ángel · defecto 1:** la memoria pico medía acumulado entre corridas; se corrigió con
  `tracemalloc.reset_peak()` por réplica para que cada medición fuera independiente.
- **Ángel · defecto 2 (el importante):** el instrumento medía tiempo y memoria en la misma
  corrida. Al perfilar por etapas, las partes sumaban 1.54 s pero el total reportado era 7.64 s:
  `tracemalloc` **infla el tiempo 6.1x** (1.56 s → 9.49 s). Se estaba cronometrando al medidor,
  no al pipeline. Se corrigió separando las dos mediciones en corridas distintas, y se rehízo
  toda la línea base.
- **Ángel · defecto 3:** con diferencias constantes (la memoria resultó determinista), Wilcoxon
  devolvía p = 1.0, que se leería como "no hay mejora" cuando la diferencia era exacta y de
  8.2 MB. Se separó el caso "sin diferencia" del caso "diferencia determinista".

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
