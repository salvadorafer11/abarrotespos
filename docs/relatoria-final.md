# Relatoría final · AbarrotesPOS (Trusted Data Lab), de E0 a E4

**Equipo:** Ángel Salvador Álvarez Fernández (Análisis Estadístico) · Julio Alberto Orozco Téllez (Ingeniería de Datos) · José Rey Sánchez Navarro (Calidad en los Sistemas de Información) · **TecNM campus Colima, diciembre de 2026**

Integra las relatorías de etapa ([E2](relatoria-E2.md), [E3](relatoria-E3.md)) y la reflexión de cada integrante.

## 1. Qué nos propusimos

Un observatorio de datos que un cliente real pudiera usar y pagar. Primero fue **ObraPrecio**, presupuestos de construcción con precios reales (E0 y E1, repositorio `tdl-observatorio-electrico`). El 22 de noviembre cambiamos a **AbarrotesPOS**: una tienda de barrio que vende todos los días pero no sabe cuánto gana, qué producto le deja más ni cuánto surtir. Las tres preguntas del cliente:

1. **¿De dónde salen los datos?** Ventas del punto de venta, clima (Open-Meteo), competencia (OpenStreetMap) y precios de mercado (PROFECO), con linaje hasta el archivo original.
2. **¿Cómo saben que es cierto?** Pronóstico probado contra semanas que no vio, experimento factorial y análisis multivariado, con sus supuestos revisados.
3. **¿Por qué confiar en el sistema?** Puerta de calidad con cuarentena, más de 75 pruebas en CI, no regresión, ISO 25010 y 25012, y auditoría externa.

## 2. Qué hicimos (cronología)

| Fecha | Etapa | Qué se hizo | Responsable | Horas |
|---|---|---|---|---|
| hasta 13-nov | E0–E1 | ObraPrecio: extractores, capa bronce, pronóstico y CI (repositorio anterior) | Equipo | _llenar_ |
| 18 y 20-nov | — | Asesorías con el profe Mónico: pymes con ventas pero sin analítica; el producto debe venderse | Ángel | _llenar_ |
| 22-nov | — | Cambio de tema a AbarrotesPOS ([`E2/pivote-abarrotespos.md`](E2/pivote-abarrotespos.md)) | Equipo | _llenar_ |
| 23-nov | E2 | Pipeline medallón con puerta de calidad; extractores de clima y OSM; experimento 2³ con réplicas y bloqueo, 2⁴ contra 2⁴⁻¹; ISO 25010/25012 y plan SQA | Los tres | _llenar_ |
| 24 a 27-nov | E2 | Tablero rediseñado, informe del mes, PROFECO (44,844 precios), buscador | Julio | _llenar_ |
| 30-nov | E3 | Capa oro de 7 tablas, optimización medida (−68 % de tiempo, p < 0.0001), dataset CC BY 4.0 con datasheet, pruebas de oro y no regresión, contrato de la capa oro | Ángel, Julio, José Rey | _llenar_ |
| 1-dic | E3–E4 | Pronóstico y mapa multivariado (PCA, MANOVA); cierre de la auditoría recibida (6 de 6) y auditoría al equipo de Elías (7 hallazgos); catálogo con fotos; MoProSoft/CMMI y PSP; demo en vivo y guion del Demo Day | Los tres | _llenar_ |
| 2-dic | E4 | Instalador de Windows probado en CI, instalación de un comando, carga de ventas reales con anonimizado; reporte de inteligencia y modelo de negocio | Ángel, Julio | _llenar_ |
| 2-dic | E4 | Visita a una tienda de abarrotes en Colima: entrevista de 9 preguntas, demo de las vistas del tablero y propuesta de $199 al mes. Aceptó la prueba de 30 días y firmó la hoja de acuerdo ([`E4/visita-cliente.md`](E4/visita-cliente.md)). Edición del video de evidencia con rostros difuminados | Ángel | _llenar_ |

## 3. Qué decidimos y por qué

| Decisión | Alternativas descartadas | Por qué |
|---|---|---|
| Cambiar de ObraPrecio a AbarrotesPOS | Seguir con ObraPrecio; sistema médico; camiones | Construcción necesitaba clientes muy específicos y a contratistas no les conviene transparentar precios; los datos médicos no son públicos; en cualquier colonia hay tiendas |
| Ventas sintéticas declaradas (`pos_demo`) | Inventar que eran reales; esperar al cliente | Ninguna tienda en frío compartió sus tickets. Declararlo es honesto y deja el método listo para datos reales |
| PROFECO de Guadalajara | Raspar Walmart, Soriana o La Comer | PROFECO no tiene precios de Colima en 2026, y las cadenas lo prohíben en robots.txt o en sus términos |
| Plata en Parquet y oro en CSV | Todo en CSV o todo en Parquet | Parquet escribe 14 veces más rápido y pesa 17 veces menos; el oro lo leen el tablero y Calidad en CSV |
| Excluir del dataset abierto los fiados y la competencia | Publicar todo | Minimización de datos; OpenStreetMap es ODbL, incompatible con CC BY 4.0 |
| Pronóstico: regresión con calendario | El de menor RMSE (SARIMAX) | Sus residuos tenían patrón (Ljung-Box p < 0.001); el elegido pasa (p = 0.36) con apenas $36 más de error al día |
| Leer Pillai en la MANOVA | Wilks | No hay normalidad multivariada y Box M da p = 0.017; Pillai es el más robusto |
| En la visita, demo con la tienda simulada y aviso al empezar | Capturar sus ventas antes de la demo | No tenía ventas capturadas (lleva libreta). Avisarle evita que crea que los números son suyos; sus ventas entran en la prueba de 30 días |

## 4. Qué salió mal y cómo lo corregimos

| # | Defecto | Etapa | Corrección |
|---|---|---|---|
| 1 | Experimento E2: los residuos no eran normales al mezclar máquinas | E2 | Modelo en logaritmo |
| 2 | `tracemalloc` inflaba el tiempo medido 6.1 veces (la línea base de 7.64 s era falsa) | E3 | Tiempo y memoria en corridas separadas; se rehízo la línea base |
| 3 | Wilcoxon daba p = 1.0 con diferencias constantes distintas de cero | E3 | Separar "sin diferencia" de "diferencia determinista" |
| 4 | d de Cohen salía 0 cuando la desviación era 0 | E3 | Reportar "no aplica" |
| 5 | Pruebas de oro planteadas con nombres de tabla equivocados | E3 | Se escribieron contra las salidas reales de `oro()` |
| 6 | Empates no deterministas en `precios_por_cadena` | E3 | Ordenamiento estable con desempate por cadena, tienda, marca y presentación, con prueba |
| 7 | El primer ganador del pronóstico no pasaba Ljung-Box (faltaba la quincena) | E4 | Calendario como variable externa; criterio de selección con residuos limpios |
| 8 | `scikit-learn` y `streamlit` no estaban en `requirements.txt`: en una computadora nueva no arrancaba | E4 | Agregados; instalación desde cero probada |
| 9 a 14 | Los 6 hallazgos de la auditoría del equipo de Elías (README, no regresión omitida en CI, reproducción de la optimización, linaje del clima, publicación de ventas reales, publicación incompleta) | E3–E4 | Cerrados 6 de 6, cada uno con prueba ([`calidad/cierre-auditoria-E3.md`](calidad/cierre-auditoria-E3.md)) |

## 5. Qué aprendimos

> Cada integrante escribe aquí **en sus palabras** qué aprendió en las tres materias: lo que de verdad puede explicar en la defensa.

### Ingeniería de Datos
**Julio:** _pendiente_

**Ángel:** _pendiente_

**José Rey:** _pendiente_

### Análisis Estadístico
**Ángel:** _pendiente_

**Julio:** _pendiente_

**José Rey:** _pendiente_

### Calidad en los Sistemas de Información
**José Rey:** _pendiente_

**Ángel:** _pendiente_

**Julio:** _pendiente_

## 6. Evidencias

- Etiquetas: `e2`, `e3` y `e4` (esta entrega).
- Análisis: [`analisis/README.md`](analisis/README.md) · Optimización: [`E3/optimizacion.md`](E3/optimizacion.md) · Dataset: [`../data/publicado/`](../data/publicado/) y [`E3/datasheet.md`](E3/datasheet.md) · Contrato de oro: [`E3/contrato-oro.md`](E3/contrato-oro.md)
- Calidad: [`calidad/`](calidad/) (ISO 25010/25012, auditorías, MoProSoft/CMMI, PSP)
- E4: [`E4/ENTREGA.md`](E4/ENTREGA.md), [`E4/reporte-inteligencia.md`](E4/reporte-inteligencia.md), [`E4/modelo-negocio.md`](E4/modelo-negocio.md), `reporte-final.pdf`
- Para correrlo: [`../INSTALAR.md`](../INSTALAR.md) o el instalador de Windows en Releases

## Uso de IA generativa (herramienta y para qué)

| Integrante | Herramienta | Para qué |
|---|---|---|
| Ángel | Claude | Programar los scripts de análisis, medición, instalador y demo; redactar borradores de documentos y mensajes del equipo; editar el video de la visita (sincronía con la grabadora, subtítulos y difuminado de rostros). Revisé, corrí y puedo explicar cada resultado |
| Julio | Claude (Claude Code) | Extractor de PROFECO, tablero, catálogo, pruebas y contrato de la capa oro (ver [relatoría E3](relatoria-E3.md)) |
| José Rey | Codex (ChatGPT) | Pruebas de oro y no regresión, métricas, ISO 25012, MoProSoft/CMMI y PSP |

_Cada integrante revisa su fila y la ajusta en sus palabras._
