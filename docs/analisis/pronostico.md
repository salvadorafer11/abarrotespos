# Pronóstico de la venta diaria

Responsable: Ángel Salvador Álvarez Fernández (Análisis Estadístico) · Script: `laboratorio/pronostico.py` · Resultados: `laboratorio/resultados/pronostico_*`

> **Sobre los datos.** Las ventas son de la demostración sintética (`pos_demo`, semilla 42, 1-ene-2025 a 15-nov-2026, 684 días) porque todavía no hay un cliente que comparta sus tickets. El simulador incluye fin de semana, quincena, eventos locales y calor. Lo que se valida aquí es el **método**: con ventas reales (`pos_cliente`) se corre el mismo comando sin cambiar una línea.

Para reproducirlo: `python -m laboratorio.pronostico` (unos 12 s).

## 1. Caracterización y descomposición

- La venta promedio es **$8,939 por día**. La semana manda: sábado y domingo venden alrededor de **17 % más** que el promedio, y de lunes a viernes, entre 7 % y 8 % menos (factor estacional: lun 0.93 · mar 0.94 · mié 0.94 · jue 0.92 · vie 0.93 · sáb 1.17 · dom 1.17).
- **Se eligió el modelo multiplicativo**, y no el aditivo, por dos mediciones. La amplitud semanal crece con el nivel: la correlación entre la media y la desviación de cada semana es **r = 0.43**. Además, el residuo relativo es menor con la forma multiplicativa (0.082 contra 0.088). Tiene sentido de negocio: la quincena no suma un monto fijo, multiplica lo que ya se vendía.
- Gráfica: `laboratorio/resultados/pronostico_descomposicion.png`.

## 2. Estacionariedad y autocorrelación

| Prueba | Estadístico | p | Lectura |
|---|---|---|---|
| Dickey-Fuller aumentada, nivel | −4.90 | 0.00004 | Se rechaza la raíz unitaria: la serie **es estacionaria**, no tiene tendencia que se dispare |
| Dickey-Fuller, diferencia estacional (7) | −8.63 | < 0.0001 | Estacionaria también tras quitar la semana |

En la ACF salen picos en los rezagos 7, 14, 21 y 28 que bajan despacio. Esa es la huella de la semana. La PACF se corta después de los primeros rezagos. Gráfica: `laboratorio/resultados/pronostico_acf_pacf.png`.

## 3. Modelos comparados

Se apartaron los **últimos 28 días** como prueba. Ningún modelo los vio al ajustarse.

| Modelo | Parámetros (justificación) | MAE | RMSE | MAPE | Ljung-Box p (14 rezagos) |
|---|---|---|---|---|---|
| Suavizamiento simple | α = 0.19, estimado por máxima verosimilitud | $1,440 | $1,569 | 17.4 % | < 0.001 |
| Holt (tendencia amortiguada) | α = 0.19, β ≈ 0, φ = 0.96. β ≈ 0 confirma que no hay tendencia (coincide con Dickey-Fuller) | $1,439 | $1,568 | 17.4 % | < 0.001 |
| Holt-Winters multiplicativo | α = 0.53, γ ≈ 0, φ = 0.86, periodo 7. Multiplicativo por la sección 1 | $680 | $951 | 7.4 % | < 0.001 |
| SARIMA (2,1,2)(1,0,1)₇ | Orden por AIC entre 18 candidatos; la parte estacional se fija por los picos de la ACF en 7, 14 y 21 | $710 | $880 | 8.6 % | 0.001 |
| SARIMAX (mismo orden + quincena y eventos) | Calendario como variables externas | $463 | $552 | 5.6 % | 0.0007 |
| **Regresión con calendario (ARIMAX 0,0,0)** | Día de la semana, quincena y eventos; ARMA(0,0) porque los residuos ya son ruido blanco | **$494** | **$588** | **6.1 %** | **0.36** ✔ |

**Criterio de selección.** Gana el de menor RMSE **entre los modelos cuyos residuos son ruido blanco**. El SARIMAX tiene el error más bajo, pero sus residuos todavía guardan un patrón (p = 0.0007). Con un patrón así, el intervalo que da no sería creíble. La regresión con calendario se equivoca solo $36 más por día y es la única que pasa la prueba. Gráfica: `laboratorio/resultados/pronostico_comparacion.png`.

Se probó también la temperatura (exceso sobre 30 °C) como variable. Su efecto salió prácticamente en cero, así que se dejó fuera. Así el pronóstico no depende de adivinar el clima.

**Lo que dice el modelo ganador** (efectos en pesos sobre un lunes normal de $7,901):
quincena **+$1,678** · sábado **+$2,116** · domingo **+$2,039** · cabalgata **+$7,739** · fiestas charrotaurinas **+$3,635** · Navidad **+$2,490** · de martes a viernes, entre −$84 y +$51 (sin diferencia práctica).

## 4. Residuos

Ljung-Box sobre los residuos del ganador: Q(7) = 4.91, **p = 0.67**; Q(14) = 15.33, **p = 0.36**. No queda autocorrelación, así que el modelo ya capturó la estructura de la serie.

Un hallazgo del proceso: el primer criterio fue el de menor RMSE, y ese daba un SARIMA con residuos que fallaban Ljung-Box. Al revisarlo se vio que lo que faltaba era la **quincena**, que cae en días del mes y no de la semana. Sin ella, ningún modelo semanal la puede ver.

## 5. Pronóstico explicado al dueño

Archivo: `laboratorio/resultados/pronostico_14dias.csv` (16 al 29 de noviembre de 2026). Visible en el tablero, vista **Pronóstico**.

> "En las próximas dos semanas vas a vender alrededor de **$120,600**. Un día normal entre semana anda por **$7,900**, y lo razonable es que caiga entre $6,800 y $9,000. Los sábados y domingos suben a unos **$10,000** (entre $8,900 y $11,100). El 16 es quincena: espera unos **$9,600**. Surte para el fin de semana el viernes. Cuando probamos el modelo contra cuatro semanas que no conocía, se equivocó en promedio **6 %** por día."

Banda del 95 %: ±$1,092 por día. Es angosta porque la demo tiene poco ruido. Con ventas reales se espera más ancha, y así se le dirá al cliente.
