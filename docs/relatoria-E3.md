# Relatoría de etapa — E3

**Proyecto:** AbarrotesPOS · **Entrega:** E3 (Capa Oro, Optimización y Dataset Publicado)
**Fecha:** 30 de noviembre de 2026 · **Equipo:** Julio (Ing. de Datos), Ángel (Análisis), José Rey (Calidad)

> Cada integrante completa su columna antes del cierre. Lo de Análisis (Ángel) ya está escrito;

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

**Ingeniería de Datos (Julio).** Ante el riesgo de no llegar a la hora de entrega, se preparó en
la rama `respaldo-e3` la capa oro ampliada a 7 tablas, las 4 optimizaciones medidas, el dataset
publicado bajo CC BY 4.0 y su datasheet. Julio lo revisó, confirmó que se une sin conflictos con
`main` (que ya trae su integración de PROFECO, el tablero y el informe del mes del PR #3), que el
pipeline corre y que pasan las pruebas, y el equipo decidió usarlo.
Para E3 aporté la fuente nueva de precios de mercado. `extractores/precios_profeco.py` lee el
portal de datos abiertos de PROFECO ("Quién es Quién en los Precios"), descarga el archivo del
año (75 MB) y guarda en bronce los precios de la zona con el SHA-256 del archivo oficial. PROFECO
no registra precios en Colima en ninguna de las 20 quincenas de 2026, así que se usa la zona
metropolitana de Guadalajara: 44,844 precios de octubre de 2026. No se usaron los sitios de las
cadenas, porque Soriana prohíbe la extracción en sus términos de uso y La Comer, Walmart y
Chedraui la bloquean en robots.txt. `pipeline/precios.py` empareja 21 de los 25 productos de la
tienda con 949 ofertas, lleva cada precio a la misma cantidad, descarta tamaños distintos y
precios atípicos, señala las marcas propias y escribe en oro el comparativo por producto y el
índice por cadena, con linaje. En el tablero agregué la sección Precios con un buscador que
tolera errores de dedo, el informe del mes y una prueba que abre cada vista. Escribí el contrato
de la capa oro (`docs/E3/contrato-oro.md`): 9 tablas con columnas, llaves y reglas, y los
cuadres entre tablas comprobados al centavo (venta $6,114,600.00, ganancia $1,522,863.30). Al
integrar, corregí el desempate inestable en precios (defecto 5).

**Calidad (José Rey).** Se agregaron `tests/test_oro.py` (cada tabla oro existe, trae sus
columnas, linaje y totales que cuadran contra plata) y `tests/test_no_regresion.py` (compara por
clave las 4 tablas oro comunes entre `23db671` y la versión optimizada `bcd64a2`, con tolerancia
1e-8). Se documentaron `docs/calidad/metricas-E3.md` y `docs/calidad/iso25012-dataset.md`
(evaluación ISO/IEC 25012 del dataset publicado). Al integrar todo: 61 pruebas aprobadas y
no-regresión 14/14. La auditoría cruzada (`docs/calidad/auditoria-cruzada-E3.md`) tiene la
metodología lista y queda pendiente de que se asigne el equipo auditado.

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
- **José Rey · defecto 4:** las pruebas de la capa oro se habían planteado con nombres de tabla que
  no coincidían con las salidas reales de `oro()`; Codex lo detectó y las pruebas se escribieron
  contra las salidas reales del código.
- **Integración · defecto 5 (abierto, responsable Julio):** en `precios_por_cadena`, la columna
  `mas_barata_en` cambia entre el archivo guardado y una corrida nueva del mismo `main` (p. ej.
  Wal-mart 1 → 0). Causa: `pipeline/precios.py` ordena con `sort_values("precio_equivalente")`,
  que no es estable, y en un empate de precio gana la cadena que venga primero. No viene de la
  optimización (la versión integrada da exactamente lo mismo que `main`) y la tabla no va en el
  dataset publicado. Corrección propuesta: desempatar por nombre,
  `sort_values(["precio_equivalente", "cadena_comercial"], kind="mergesort")`.

## 5. ¿Qué se aprendió?

- Una optimización **no se presume, se prueba**: con intervalo de confianza y p-valor.
- Validar el propio instrumento (que no marque mejoras donde no las hay) le da credibilidad al
  resultado frente a quien lo revise.

## 6. Declaración de uso de IA

| Integrante | Herramienta | Para qué |
|---|---|---|
| Ángel | Claude | Estructurar el instrumento de medición y el análisis estadístico (benchmark, prueba pareada, IC, gráfica) y redactar los documentos. Todos los números salen de correr los scripts; el autor reproduce y explica cada paso. |
| Julio | Claude (Claude Code) | Extractor y comparación de precios de PROFECO, rediseño del tablero (informe del mes, sección Precios, dibujos de productos y buscador), pruebas (precios, buscador y AppTest del tablero), contrato de la capa oro, corrección del desempate en precios, unión de ramas y borradores de documentos. Revisé, corrí y puedo explicar cada parte. |
| José Rey | Codex | Escribir y verificar las pruebas de la capa oro y de no-regresión, y redactar las métricas E3 y la evaluación ISO 25012. _(José Rey confirma o ajusta.)_ |

Regla del equipo: lo que no se pueda explicar en la defensa, no cuenta.
