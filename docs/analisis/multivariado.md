# Mapa multivariado de los días de venta

Responsable: Ángel Salvador Álvarez Fernández (Análisis Estadístico) · Script: `laboratorio/multivariado.py` · Resultados: `laboratorio/resultados/multivariado_*` · En el tablero: vista **Pronóstico**

> Datos: 684 días de la demo sintética (`pos_demo`). Se valida el método; con ventas reales se corre igual.

Para reproducirlo: `python -m laboratorio.multivariado`.

## 1. Matriz y normalidad multivariada

**Siete variables por día:** tickets, piezas, venta, ganancia, venta a fiado, temperatura máxima y lluvia. Matriz: `multivariado_correlacion.png`.

- Tickets, piezas, venta y ganancia van casi juntas (r > 0.96). El fiado se mueve con ellas, pero menos (r ≈ 0.43). El clima casi no se relaciona con el volumen de venta.
- Por esa colinealidad, la matriz de 7 variables está mal condicionada (número de condición 7.3 × 10⁵). Para las pruebas de normalidad se usan 5 variables no redundantes: tickets, ganancia, fiado, temperatura y lluvia.

| Prueba | Resultado | Lectura |
|---|---|---|
| Mardia, asimetría | b₁,ₚ = 3.33, χ² = 380 (20 gl), p < 0.001 | Se rechaza la normalidad |
| Mardia, curtosis | b₂,ₚ = 32.6 contra 24 esperado, z = 16.2, p < 0.001 | Colas más pesadas que la normal |
| Henze-Zirkler | HZ = 2.50, p < 0.001 | Confirma el rechazo |
| Sin la lluvia (4 variables) | Se sigue rechazando (p < 0.001) | No es solo la lluvia, con muchos días en cero |

En la Q-Q de Mahalanobis (`multivariado_qq_mahalanobis.png`), el 5.4 % de los días cae arriba del cuantil 97.5 de χ², contra el 2.5 % esperado. **La causa tiene sentido:** los días son una mezcla de regímenes (entre semana, fin de semana, quincena y eventos), y una mezcla de normales no es normal. Por eso, en la MANOVA se lee la **traza de Pillai**, que es la más robusta cuando falla la normalidad y las covarianzas no son iguales.

## 2. Componentes principales (variables estandarizadas)

Las variables se estandarizaron (media 0, desviación 1) porque están en unidades distintas (pesos, piezas, grados, milímetros). Sin estandarizar, la venta en pesos dominaría todo.

| Componente | Eigenvalor | Varianza | Acumulada | Variables que más pesan | Nombre |
|---|---|---|---|---|---|
| CP1 | 4.28 | 61.1 % | 61.1 % | ganancia, piezas, venta, tickets (≈ 0.48 cada una), fiado 0.30 | **Volumen del día** |
| CP2 | 1.43 | 20.4 % | 81.5 % | lluvia +0.71, temperatura −0.70 | **Clima: lluvioso y fresco contra seco y caluroso** |
| CP3 | 0.68 | 9.7 % | 91.2 % | venta a fiado +0.95 | **Crédito** |

Por el criterio de Kaiser (eigenvalor > 1) se quedan 2 componentes, que explican el 81.5 %. La CP3 se reporta porque tiene lectura de negocio clara.

**Biplot** (`multivariado_pca_biplot.png`). Los días de fin de semana se cargan a la derecha en CP1, hacia más volumen. La flecha del fiado va con el volumen, pero separada: hay días de mucho fiado que no son de mucha venta. Las flechas del clima apuntan en otra dirección: **el clima no explica cuánto se vende**. Eso coincide con el pronóstico, donde el calor salió con efecto casi nulo.

**Para el dueño:** "Lo que distingue un buen día de uno malo es, sobre todo, cuánta gente entra (61 %). El clima es otra historia aparte. Y el fiado se mueve un poco por su cuenta: vale la pena vigilarlo aparte."

## 3. MANOVA de dos factores

- **Respuestas:** tickets, ganancia y venta a fiado. Se eligieron por estar correlacionadas pero sin ser redundantes (r de 0.43 a 0.96).
- **Factores:** fin de semana (sí/no) × quincena (sí/no).
- **Datos:** 644 días sin evento especial, para aislar esos dos factores.

| Efecto | Wilks Λ | Pillai V | F | p |
|---|---|---|---|---|
| Fin de semana | 0.259 | 0.741 | 607.4 | < 0.001 |
| Quincena | 0.522 | 0.479 | 195.1 | < 0.001 |
| **Fin de semana × quincena** | 0.981 | 0.019 | 4.14 | **0.006** |

Medias por celda (ganancia por día): entre semana normal **$1,975** · entre semana en quincena **$2,362** · fin de semana normal **$2,462** · **fin de semana en quincena $2,941**.

**Interpretación.** Wilks y Pillai coinciden en todo. El fin de semana es el efecto más fuerte: con Wilks 0.26, queda solo el 26 % de la variación sin explicar. La **interacción es significativa**: si los efectos se sumaran, el fin de semana en quincena daría $2,849, y en realidad da $2,941. **Se potencian**, porque los dos efectos multiplican la venta, no le suman una cantidad fija.

**Supuestos.** La normalidad multivariada no se cumple (sección 1). La prueba M de Box da χ² = 33.0 (18 gl), p = 0.017: las covarianzas no son del todo iguales entre celdas. Con n = 644 y celdas desbalanceadas, por eso se reporta **Pillai**, el estadístico más robusto a ambas violaciones. La conclusión no cambia con ningún estadístico.

**¿Por qué no tres ANOVA por separado?** Los tres ANOVA (`anovas_por_separado_p` en `multivariado.json`) también dan fin de semana y quincena significativos. Pero la interacción sale significativa en tickets y ganancia (p = 0.002) y **no** en fiado (p = 0.079). Correr tres pruebas a α = 0.05 sube la probabilidad de un falso positivo hasta cerca del 14 %. Además, tratan como independientes tres respuestas que no lo son (tickets y ganancia, r = 0.96). La MANOVA hace **una sola prueba con la correlación incluida** y responde la pregunta del negocio: ¿el día cambia el **perfil completo** de la tienda? Sí.

## 4. El mapa en el tablero

La vista **Pronóstico** del tablero (`streamlit run tablero/app.py`) muestra el biplot con su lectura de negocio en una línea, junto al pronóstico de dos semanas.
