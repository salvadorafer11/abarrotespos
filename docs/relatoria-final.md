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
| hasta 13-nov | E0–E1 | ObraPrecio: extractores, capa bronce, pronóstico y CI (repositorio anterior) | Equipo | Ángel ≈6 h · Julio ≈5 h (8 y 9-nov: estructura del observatorio, serie de CENACE en bronce, cambio de Open-Meteo a Banxico y propuesta de E0) · José Rey 7 h |
| 18 y 20-nov | — | Asesorías con el profe Mónico: pymes con ventas pero sin analítica; el producto debe venderse | Ángel | ≈2 h (grabaciones de 46 y 40 min, más transcribirlas y revisarlas) |
| 22-nov | — | Cambio de tema a AbarrotesPOS ([`E2/pivote-abarrotespos.md`](E2/pivote-abarrotespos.md)) | Equipo | Ángel ≈2 h · Julio ≈1 h (leer la propuesta del cambio y acordar qué parte de datos me tocaba) · José Rey 24 h (incluye el tiempo que el equipo le dio a pensar y discutir el cambio, repartido en varios días) |
| 23-nov | E2 | Pipeline medallón con puerta de calidad; extractores de clima y OSM; experimento 2³ con réplicas y bloqueo, 2⁴ contra 2⁴⁻¹; ISO 25010/25012 y plan SQA | Los tres | 5.9 h cronometradas en la bitácora PSP ([registro de E2](relatoria-E2.md)); José Rey estima 8 h en total incluyendo lo no cronometrado |
| 24 a 27-nov | E2 | Tablero rediseñado, informe del mes, PROFECO (44,844 precios), buscador | Julio | ≈12 h (cuatro días: rediseño del tablero el 24 y 25, informe del mes el 26 y 27, PROFECO, buscador y pruebas del tablero el 27) |
| 30-nov | E3 | Capa oro de 7 tablas, optimización medida (−68 % de tiempo, p < 0.0001), dataset CC BY 4.0 con datasheet, pruebas de oro y no regresión, contrato de la capa oro | Ángel, Julio, José Rey | Ángel ≈4.5 h · Julio ≈3 h (unir el respaldo de Ángel, contrato de la capa oro, corrección del desempate y mi párrafo de la relatoría E3) · José Rey 8 h |
| 1-dic | E3–E4 | Pronóstico y mapa multivariado (PCA, MANOVA); cierre de la auditoría recibida (6 de 6) y auditoría al equipo de Elías (7 hallazgos); catálogo con fotos; MoProSoft/CMMI y PSP; demo en vivo y guion del Demo Day | Los tres | Ángel ≈4 h · Julio ≈3 h (catálogo con fotos de Open Food Facts y fotos propias, con sus pruebas; noche del 30-nov al 1-dic) · José Rey 6 h (MoProSoft/CMMI y retrospectiva PSP) |
| 2-dic | E4 | Instalador de Windows probado en CI, instalación de un comando, carga de ventas reales con anonimizado; reporte de inteligencia y modelo de negocio; reporte técnico final en PDF | Ángel, Julio | Ángel ≈6 h · Julio ≈3 h (reporte técnico final: redacción, cifras comprobadas contra el oro y generador del PDF) |
| 2-dic | E4 | Visita a una tienda de abarrotes en Colima: entrevista de 9 preguntas, demo de las vistas del tablero y propuesta de $199 al mes. Aceptó la prueba de 30 días y firmó la hoja de acuerdo ([`E4/visita-cliente.md`](E4/visita-cliente.md)). Edición del video de evidencia con rostros difuminados | Ángel | ≈3 h (visita de 2 h con traslado de ida y vuelta, entrevista y demo; 1 h para entregar las grabaciones y revisar el video) |
| 3-dic | E4 | App de la tienda instalable en Android, iPhone o iPad que funciona sin internet (registro de ventas y cierre de caja), reflexión de las tres materias y entrega de Análisis | Ángel | ≈2 h |
| 4-dic | E4 | Reflexión de las tres materias y horas de Julio | Julio | ≈1 h |

> **Horas.** Las de Ángel son estimaciones a partir del historial de commits de cada día (repositorio anterior y actual), de la duración de las grabaciones de las asesorías y de lo que duró la visita. Incluyen el tiempo de revisar, correr y probar lo que se hizo con ayuda de IA (sección 7). Las de Julio salen del mismo criterio: la hora de sus commits en los dos repositorios y la duración de sus sesiones de trabajo con Claude Code, más el tiempo de revisar y probar. Las de José Rey son las que él reportó. Su cifra del 22-nov cubre el tiempo que el equipo le dedicó a decidir el cambio de proyecto a lo largo de varios días, no una sola jornada.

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
**Julio:** El tema de clase que más usé fue la ingesta por capas con linaje: un dato solo vale si puedes decir de dónde salió y probar que nadie lo cambió. Lo apliqué en los extractores de clima, OpenStreetMap y PROFECO. Cada captura cae en bronce tal como llegó, con su huella SHA-256. Luego pasa la puerta de calidad hacia plata (Parquet) y termina en oro con tres columnas de linaje: `fuente`, `archivo_bronce` y `capturado_utc`. Con eso, el verificador de linaje toma cualquier fila de oro y recalcula la huella del archivo original. El otro tema fue la extracción ética. Aprendí que `robots.txt` no es lo único que cuenta: Overpass y Open-Meteo son APIs con términos propios, y Walmart o Soriana prohíben el raspado, así que los precios los tomé de los datos abiertos de PROFECO (44,844 precios de octubre). Ahí entendí que la ingesta casi nunca es "descargar y listo": el archivo viene en RAR, Colima no aparece en 2026 y tuve que declarar Guadalajara como zona de referencia en lugar de esconderlo. Además, comparar precios exige convertir cada presentación a una cantidad equivalente (por kilo, por litro o por pieza). En la optimización de E3 vi que el formato también es una decisión de ingeniería: Parquet escribe 14 veces más rápido y pesa 17 veces menos que CSV. Por eso plata quedó en Parquet y oro en CSV, que es lo que leen el tablero y Calidad. Y escribir el contrato de la capa oro me enseñó que una tabla sin contrato (columnas, tipos, llaves y cuadres) es una promesa que nadie puede revisar.

**Ángel:** Del profe Román me quedo con *GIGO*: la calidad de la ingesta pone el techo de todo lo demás, y ningún modelo arregla un dato mal capturado. Yo no llevo la parte de datos, pero la usé a diario: todo mi análisis lee solo la capa oro, y sus números solo valen porque antes pasaron por bronce (con su SHA-256) y por la puerta de calidad de plata. Cuando escribí el cargador de ventas de la tienda (`extractores/ventas_cliente.py`) apliqué los controles de monitoreo temprano que vimos en clase: primero el esquema (si falta una columna obligatoria, no carga nada), luego la fecha válida, y los nombres de los clientes de fiado se cambian por claves `F001` antes de guardar. Los tickets con cantidades o precios fuera de rango no se borran: se van a cuarentena con su motivo, porque eliminar registros mete sesgo. Eso es lo que enseña la demo de la caja del día con tres tickets malos a propósito. La visita me dio otra lección de ingesta: la clienta lleva sus ventas en libreta, así que su primera carga será captura a mano, el punto donde más errores entran. Por eso la plantilla valida al cargar y no después. Y del experimento factorial salió algo que Román repetía sobre formatos: guardar en Parquet hizo el pipeline 81 % más rápido que en CSV.

**José Rey:** no cursa esta materia; en el equipo lleva la parte de Calidad, y su reflexión está en esa sección.

### Análisis Estadístico
**Ángel:** Lo que más me deja la materia del profe Mónico es elegir el modelo por evidencia y no por gusto. En el pronóstico seguí el orden que vimos en la unidad 3: primero la tendencia, después la estacionalidad y al final lo irregular. Elegí la descomposición **multiplicativa** porque la amplitud semanal crece con el nivel (la "boca de cocodrilo"), comprobé la estacionariedad (Dickey-Fuller, p = 0.00004) y leí la ACF con picos cada 7 días. Comparé seis modelos con 28 días que no habían visto y ganó la regresión con calendario (MAPE 6.1 %), pero la escogí porque además sus residuos son ruido blanco (Ljung-Box p = 0.67 y 0.36). De la unidad 2 aprendí a decirlo bien: no rechazar H₀ no prueba que no haya autocorrelación, solo que no hay evidencia de ella. En el factorial 2³ de E2 usé ANOVA con bloque y la t de Welch para confirmar el 81 % de mejora. En el multivariado, como se rechazó la normalidad (Mardia y Henze-Zirkler) y Box M dio p = 0.017, leí Pillai y no Wilks. Así salió que la quincena en fin de semana sube la ganancia 49 % (interacción p = 0.006). Lo más difícil fue comunicarlo: decirle a la dueña "en un día de $8,000 son como $500 arriba o abajo" en lugar de un intervalo del 95 %. Y apliqué el algoritmo del profe para las ideas: ¿me van a pagar?, ¿tengo por lo menos un cliente? La respuesta llegó el 2 de diciembre, cuando una tienda real aceptó la prueba a $199 al mes.

**Julio:** De la materia del profe Mónico usé dos temas: las medidas de tendencia central frente a valores atípicos y la comparación de dos versiones con una prueba pareada. Lo primero lo apliqué en la comparación de precios de PROFECO. El promedio se deja jalar por unos cuantos precios mal capturados. Por eso el precio de referencia es la **mediana** de todas las ofertas del producto, y antes se descartan los precios fuera de 0.35 a 3 veces esa mediana como error de captura. También se separan las marcas propias de las cadenas y el ahorro se mide contra marcas comerciales, para no comparar cosas distintas. Lo segundo lo vi en la optimización de E3, que Ángel midió sobre mi pipeline. Una sola corrida más rápida no prueba nada; hicieron falta 10 réplicas por versión y una prueba pareada para decir que el tiempo bajó 68 % con p < 0.0001. Lo que más me sorprendió fue que el instrumento puede ensuciar la medición: `tracemalloc` inflaba el tiempo 6.1 veces y la primera línea base (7.64 s) era falsa. Aprendí que antes de creerle a un número hay que preguntarse cómo se midió, y que la conclusión se le dice al dueño en su idioma: "esta cadena es 10 % más barata que el mercado", no "la mediana del índice es 90".

**José Rey:** no cursa esta materia; en el equipo lleva la parte de Calidad, y su reflexión está en esa sección.

### Calidad en los Sistemas de Información
**José Rey:** En Calidad aprendí que prevenir defectos empieza desde que planeamos qué vamos a revisar y cómo lo vamos a comprobar. En AbarrotesPOS lo apliqué en el Plan SQA, donde quedaron definidos los responsables, los criterios de calidad y las pruebas. Con apoyo de Claude Code revisé las mediciones de E2 y registré cinco defectos. Uno me quedó muy claro: la comparación de los CSV contaba campos vacíos como si fueran cambios. Eso me enseñó a revisar primero si la medición está contando lo que quiero medir.

**Ángel:** De la maestra Isis entendí la cadena error → defecto → fallo y que se corrige el defecto, no el síntoma. Por eso cada relatoría trae sus defectos con causa y corrección, y cuando el equipo de Elías nos auditó, cerramos los 6 hallazgos con una prueba que se puede volver a correr, no con una promesa. Cuando nos tocó auditar a nosotros (7 hallazgos, uno crítico: su CI en rojo desde E3), aprendí lo que vimos de la contabilización de defectos: cada hallazgo necesita evidencia que otro pueda reproducir (archivo y línea), severidad y una forma de verificar la corrección. Del primer principio de la calidad total, el enfoque al cliente, la visita me dio la prueba más clara: en ISO 25010 teníamos la capacidad de interacción en 0 de 5 tareas porque nadie del sector lo había usado, y en 20 minutos la dueña nos dijo qué le sirve (control de ventas y surtido) y qué le sobra (la vista de fiado, porque ella no fía). Y la lección de la unidad 2 que más sentí fue que la gestión del tiempo es una estrategia de calidad: si se aprieta el tiempo sin recortar el alcance, la víctima es la calidad. En la última semana, el instalador, la visita y la edición del video compitieron por las mismas noches, y lo que se sacrificó fue el margen para revisar con calma.

**Julio:** El tema de Calidad que más me tocó fue la cadena error → defecto → fallo y la idea de corregir el defecto, no el síntoma. Lo viví con el defecto 5 de E3: en `precios_por_cadena`, cuando dos ofertas tenían el mismo precio, el orden cambiaba de una corrida a otra. El error fue mío al suponer que ordenar por precio era suficiente. El defecto estaba en el código: un ordenamiento sin desempate. El fallo era que el CSV salía distinto con los mismos datos y la prueba de no regresión no podía confiar en él. Regenerar el archivo hasta que coincidiera habría sido arreglar el síntoma. La corrección real fue un ordenamiento estable con desempate por cadena, tienda, marca y presentación, más una prueba que lo comprueba. El otro tema fue que la calidad se demuestra con pruebas que otro puede correr. Por eso el tablero tiene una prueba de humo que abre cada vista en el CI, y el buscador y el catálogo tienen sus propias pruebas. Si una vista truena, el cambio no se une. Al escribir el contrato de oro usé los cuadres como prueba de consistencia de ISO 25012: la venta total da $6,114,600.00 en todas las tablas que la reportan. Y aprendí que un número puede verse bien y aun así ser un defecto: 1938.3 en una computadora y 1938.3000000000002 en otra. El dinero debe redondearse a centavos antes de compararse.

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
| Julio | Claude (Claude Code) | Extractor de PROFECO, tablero, catálogo, pruebas, contrato de la capa oro, reporte técnico final y borrador de esta reflexión (ver [relatoría E3](relatoria-E3.md)). Revisé, corrí y puedo explicar cada parte |
| José Rey | Codex (ChatGPT) y Claude Code | Pruebas de oro y no regresión, métricas, ISO 25010/25012, MoProSoft/CMMI y PSP. Revisó las mediciones de E2 y registró cinco defectos; revisó y puede explicar cada parte |

_Cada integrante revisa su fila y la ajusta en sus palabras._
