# Análisis Estadístico para Ciencia de Datos · índice de evidencias

Responsable: **Ángel Salvador Álvarez Fernández** · Docente: Mónico Sánchez Velasco · Proyecto: AbarrotesPOS (Trusted Data Lab)

Un renglón por cada criterio de Estadística del PDF del proyecto, con el enlace a su evidencia. Todo se reproduce con un comando sobre el repositorio.

```bash
pip install -r requirements-dev.txt
python -m pipeline.ejecutar            # bronce -> plata -> oro (datos que usa el análisis)
python -m laboratorio.pronostico       # E1 · pronóstico (12 s)
python -m laboratorio.multivariado     # E3 · normalidad, PCA y MANOVA (5 s)
streamlit run tablero/app.py           # vista "Pronóstico": pronóstico + mapa multivariado
```

> **Datos.** Todas las cifras salen de la demostración sintética del punto de venta (`pos_demo`, 684 días, semilla 42). Simula una tienda de barrio: fin de semana, quincena, eventos de Colima y calor. Se declara así en el tablero, el datasheet y cada documento. El método queda listo para las ventas reales del cliente (`pos_cliente`).

## E1 · Pronóstico → [`pronostico.md`](pronostico.md)

| Criterio (puntos) | Qué se hizo | Evidencia |
|---|---|---|
| Caracterización y descomposición (15) | Descomposición **multiplicativa** justificada: la amplitud semanal crece con el nivel (r = 0.43) y deja menos residuo (0.082 contra 0.088) | [`pronostico.md` §1](pronostico.md#1-caracterización-y-descomposición) · `laboratorio/resultados/pronostico_descomposicion.png` |
| Estacionariedad y autocorrelación (15) | Dickey-Fuller p = 0.00004 (estacionaria); ACF con picos en 7, 14, 21 y 28 (semana); PACF interpretada | [§2](pronostico.md#2-estacionariedad-y-autocorrelación) · `pronostico_acf_pacf.png` |
| Cuatro modelos (25) | Simple, Holt, Holt-Winters y SARIMA con parámetros estimados y justificados, más SARIMAX y regresión con calendario | [§3](pronostico.md#3-modelos-comparados) · `pronostico_metricas.csv` |
| Selección por error (20) | 28 días de prueba; MAE, RMSE y MAPE; gana el menor RMSE **con residuos limpios**: regresión con calendario, MAPE 6.1 % | [§3](pronostico.md#3-modelos-comparados) · `pronostico_comparacion.png` |
| Residuos y comunicación (15) | Ljung-Box p = 0.67 y 0.36 (aprobado); pronóstico de 14 días con intervalo del 95 % explicado al dueño | [§4–5](pronostico.md#4-residuos) · `pronostico_14dias.csv` · tablero, vista Pronóstico |

## E2 · Experimento factorial → [`relatoria-E2.md`](../relatoria-E2.md)

| Criterio (puntos) | Qué se hizo | Evidencia |
|---|---|---|
| Diseño y principios (25) | 2³ (procesos × lectura × formato), 3 réplicas, aleatorizado, bloque por máquina (nube y PC) | `laboratorio/experimento_factorial.py` · `laboratorio/resultados/corridas_2k3.csv` |
| Dos factores con interacción (20) | ANOVA de dos vías con interacción interpretada | `anova_dos_factores.csv` · `interacciones.png` |
| Completo contra fraccionado (20) | 2⁴ (16 corridas) contra 2⁴⁻¹ con D = ABC (8 corridas), alias identificados, 50 % de ahorro | `matriz_2k4_completa.csv` · `matriz_2k4-1_fraccionada.csv` · `alias_2k4-1.csv` |
| Análisis y confirmación (25) | Efectos y supuestos (modelo log por no normalidad al mezclar máquinas); óptimo confirmado con 5 corridas: −81.2 %, p = 8.6 × 10⁻⁸ | `laboratorio/experimento_E2.ipynb` · `confirmacion.csv` · `residuos.png` |

## E3 · Mapa multivariado → [`multivariado.md`](multivariado.md)

| Criterio (puntos) | Qué se hizo | Evidencia |
|---|---|---|
| Matriz y normalidad multivariada (15) | 7 variables; **Mardia** (asimetría y curtosis) y **Henze-Zirkler**: se rechaza la normalidad, con causa explicada (mezcla de regímenes); Q-Q de Mahalanobis | [§1](multivariado.md#1-matriz-y-normalidad-multivariada) · `multivariado_correlacion.png` · `multivariado_qq_mahalanobis.png` |
| Componentes principales (35) | PCA estandarizado; CP1 **volumen del día** 61.1 %, CP2 **clima** 20.4 %, CP3 **crédito** 9.7 %; biplot interpretado | [§2](multivariado.md#2-componentes-principales-variables-estandarizadas) · `multivariado_pca_biplot.png` · `multivariado_pca_cargas.csv` |
| MANOVA (25) | Fin de semana × quincena sobre tickets, ganancia y fiado; **Wilks y Pillai** interpretados, interacción significativa (se potencian), Box M y por qué no tres ANOVA | [§3](multivariado.md#3-manova-de-dos-factores) · `multivariado_manova.csv` |
| Mapa en el tablero (15) | Vista **Pronóstico**: biplot con su lectura de negocio en una línea | `tablero/app.py` (vista `analisis`) |

Además, en E3 Análisis midió la **optimización del pipeline** con prueba pareada: −68.1 % de tiempo, p < 0.0001, IC del 95 % [0.919, 1.039] s. Ver [`docs/E3/optimizacion.md`](../E3/optimizacion.md).

## Los tres hallazgos, en una línea cada uno

1. **El fin de semana y la quincena mandan, y juntos se potencian.** Un fin de semana de quincena deja $2,941 de ganancia contra $1,975 de un día normal (+49 %), más de lo que darían los dos efectos sumados (MANOVA, p = 0.006).
2. **La venta se puede pronosticar con 6 % de error** usando solo el calendario: día de la semana, quincena y eventos. El clima no hace falta.
3. **El fiado tiene vida propia.** Va con el volumen, pero forma su propio componente (CP3, 9.7 %), y su interacción no es significativa: hay que vigilarlo aparte de la venta.

Incertidumbre: los tres salen de datos simulados. El primer paso con un cliente real es correr estos mismos comandos sobre sus tickets y ver si se sostienen.

## Uso de IA

Claude (Anthropic) ayudó a escribir los scripts y a redactar. Los números salen de correr los scripts. Ángel revisó cada resultado y puede explicarlo en la defensa. Un defecto lo detectó la revisión de diagnósticos: el primer ganador por RMSE no pasaba Ljung-Box. Se corrigió cambiando el criterio de selección (ver `pronostico.md` §4).
