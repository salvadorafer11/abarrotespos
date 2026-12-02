<div class="portada">
<div class="etiqueta">TRUSTED DATA LAB · REPORTE TÉCNICO FINAL</div>
<h1>AbarrotesPOS</h1>
<div class="sub">Analítica de ventas, precios y competencia para tiendas de abarrotes de barrio</div>
<table>
<tr><td>Equipo</td><td>Ángel Salvador Álvarez Fernández (Análisis Estadístico) · Julio Alberto Orozco Téllez (Ingeniería de Datos) · José Rey Sánchez Navarro (Calidad en los Sistemas de Información)</td></tr>
<tr><td>Institución</td><td>Tecnológico Nacional de México, campus Colima</td></tr>
<tr><td>Materias</td><td>Ingeniería de Datos · Análisis Estadístico para Ciencia de Datos · Calidad en los Sistemas de Información</td></tr>
<tr><td>Repositorio</td><td>github.com/salvadorafer11/abarrotespos (etiquetas e2, e3 y e4)</td></tr>
<tr><td>Fecha</td><td>Diciembre de 2026</td></tr>
</table>
<div class="aviso-portada"><b>Sobre los datos.</b> Las ventas de este reporte son una demostración sintética (fuente <code>pos_demo</code>, semilla 42) que imita a una tienda de barrio de Colima. El clima, los comercios de la zona y los precios de mercado son capturas reales. Todo el sistema está listo para recibir las ventas reales del cliente (fuente <code>pos_cliente</code>) por el mismo camino.</div>
</div>

## Resumen

AbarrotesPOS responde tres preguntas que una tienda de barrio no puede contestar hoy: **qué vende y cuánto gana**, **cuándo vende más** (quincena, fin de semana, eventos, calor) y **a qué precio le conviene vender** frente al mercado y a la competencia de su colonia.

Los datos de cuatro fuentes entran a una capa **bronce** con su huella SHA-256, pasan una **puerta de calidad** que aparta lo que no cumple a **cuarentena** con su motivo, y llegan a una capa **oro** de nueve tablas de negocio, cada fila con su linaje. Sobre esa capa corren un pronóstico de 14 días (**6.1 % de error** en semanas que el modelo no vio), un experimento factorial que optimizó el pipeline (**−68.1 % de tiempo**, p < 0.0001) y un análisis multivariado. El resultado se entrega en un tablero web y en un dataset abierto con licencia CC BY 4.0.

La calidad se sostiene con **82 pruebas** automáticas (78 corren en cualquier computadora y 4 de no regresión en integración continua), una prueba de no regresión en integración continua, evaluaciones ISO/IEC 25010 y 25012 y una auditoría externa cuyos **6 hallazgos están cerrados**.

## 1. Arquitectura

### 1.1 Flujo de los datos

El sistema sigue una arquitectura *medallion* de tres capas. Cada capa tiene una sola responsabilidad y nunca modifica a la anterior.

<div class="flujo">
<div class="caja"><b>Fuentes</b>Punto de venta (tickets)<br>Open-Meteo (clima)<br>OpenStreetMap (comercios)<br>PROFECO (precios)<br>Open Food Facts (fotos)</div>
<div class="flecha">→</div>
<div class="caja"><b>Bronce</b>Respuesta exacta, comprimida, sin tocar. Un <code>.meta.json</code> por archivo: URL, licencia, fecha de captura y SHA-256</div>
<div class="flecha">→</div>
<div class="caja"><b>Puerta de calidad</b>Esquema Pandera con reglas de formato, rango y negocio sobre cada renglón</div>
<div class="flecha">→</div>
<div class="caja"><b>Plata</b>Datos limpios y tipados. Ventas en Parquet</div>
<div class="flecha">→</div>
<div class="caja"><b>Oro</b>9 tablas de negocio en CSV, cada fila con <code>fuente</code>, <code>archivo_bronce</code> y <code>capturado_utc</code></div>
<div class="flecha">→</div>
<div class="caja"><b>Uso</b>Tablero Streamlit<br>Dataset CC BY 4.0<br>Análisis estadístico</div>
</div>

<div class="flujo">
<div class="caja cuarentena"><b>Cuarentena</b>Lo que la puerta rechaza no se corrige ni se borra: se aparta en <code>data/cuarentena/</code> con el motivo exacto del rechazo, para revisarlo después.</div>
</div>

### 1.2 Componentes

| Componente | Archivo | Qué hace |
|---|---|---|
| Extractor ético | `extractores/base.py` | Toda petición pasa por aquí: lee robots.txt (con tiempo límite), se identifica con un User-Agent honesto, espera entre peticiones y reintenta con espera exponencial |
| Extractores por fuente | `extractores/clima.py`, `tiendas_osm.py`, `precios_profeco.py`, `imagenes_productos.py` | Uno por fuente; guardan en bronce con `extractores/bronce.py` |
| Pipeline | `pipeline/ejecutar.py` | Bronce → puerta de calidad → plata → oro, en un solo comando: `python -m pipeline.ejecutar` |
| Unión espacial | `pipeline/geo.py` | Competencia a 500 m de la tienda con GeoPandas, en metros reales (EPSG:6372) |
| Precios de mercado | `pipeline/precios.py` | Empareja el catálogo de la tienda con PROFECO y calcula la mejor alternativa por producto |
| Linaje | `pipeline/linaje.py` | Rastrea cualquier fila de oro hasta su archivo de bronce y verifica su SHA-256 |
| Dataset abierto | `pipeline/publicar_dataset.py` | Arma `data/publicado/` con licencia, README y manifiesto |
| Tablero | `tablero/app.py` | Nueve vistas: resumen, informe del mes, venta, productos, precios, catálogo, competencia, clima y crédito, y pronóstico |
| Laboratorio | `laboratorio/` | Pronóstico, experimento factorial, análisis multivariado y medición de la optimización |

### 1.3 Automatización

- **Integración continua** (`.github/workflows/ci.yml`): en cada cambio corre `ruff`, las 82 pruebas, el pipeline completo y la **no regresión** contra la base `23db671`. Un trabajo aparte de **seguridad** revisa dependencias con `pip-audit` y secretos con gitleaks. Si algo falla, el cambio no se une.
- **Captura programada** (`captura.yml`): cada día trae el clima; cada lunes, los comercios de OpenStreetMap y los precios de PROFECO; corre el pipeline, regenera el dataset publicado y deja una bitácora de cada ejecución (insumo para MTBF y MTTR).
- **Instalador de Windows** (`instalador.yml`): arma y prueba en la nube un instalador con Python portátil, para que el dueño no tenga que instalar nada a mano.

### 1.4 Contrato de la capa oro

`docs/E3/contrato-oro.md` fija las nueve tablas de oro: columnas, tipos, columnas que admiten vacíos, llave de cada tabla y reglas de negocio. Calidad escribió sus pruebas contra ese contrato. Incluye cinco **cuadres entre tablas** que deben cumplirse al centavo:

| Cuadre | Valor con los datos de demostración |
|---|---|
| Venta total, igual en ventas por día, por producto y mes, margen por producto, por evento y en plata | $6,114,600.00 |
| Ganancia total, igual en ventas por día, margen por producto y plata | $1,522,863.30 |
| Piezas vendidas, igual en ventas por día, margen por producto y plata | 264,785 |
| Venta a fiado por día = adeudo bruto por cliente | $490,128.00 |
| Días por evento = días por día de la semana = días en ventas por día | 684 |

## 2. Fuentes de datos

### 2.1 Inventario

| Fuente | Qué aporta | Acceso y licencia | Volumen |
|---|---|---|---|
| Punto de venta de la tienda | Tickets: producto, piezas, precio, costo, forma de pago, cliente de fiado | Propiedad del dueño, con su consentimiento por escrito. Hoy: demostración sintética `pos_demo` | 137,867 renglones; 684 días (1-ene-2025 a 15-nov-2026); 25 productos; 40 clientes de fiado |
| Open-Meteo | Temperatura máxima, mínima y lluvia diaria en la tienda | API pública, CC BY 4.0 | 696 días |
| OpenStreetMap (Overpass) | Comercios de abarrotes en Colima y Villa de Álvarez | API pública, ODbL | 88 comercios |
| PROFECO, "Quién es Quién en los Precios" | Precios de productos en supermercados, tiendas de conveniencia y mercados | Datos abiertos, Libre Uso MX | 44,844 precios de octubre de 2026; 949 ofertas comparables con 21 de los 25 productos |
| Open Food Facts | Foto de cada producto, por código de barras | Base abierta; fotos CC BY-SA 3.0 | Las que el dueño active con el código de barras |

### 2.2 Decisiones de ética y legalidad

La regla del proyecto es **cero datos personales** y **scraping solo donde está permitido**. Lo que esa regla obligó a decidir:

- **Fiados anónimos.** Los clientes a crédito se identifican con claves `F001`, `F002`…; nunca nombre ni teléfono.
- **Sin datos de contacto de OpenStreetMap.** Las etiquetas de teléfono, correo y sitio web se eliminan antes de llegar a bronce.
- **No se raspan las cadenas comerciales.** Soriana prohíbe en sus términos de uso "la utilización de tecnología para realizar la extracción" de información de su sitio; La Comer bloquea todo en robots.txt y Walmart y Chedraui bloquean la búsqueda. Por eso los precios salen de PROFECO.
- **PROFECO no registra Colima.** Se revisaron las 20 quincenas de 2026 y no hay ningún precio de Colima, así que se usa la zona metropolitana de Guadalajara, la más cercana con datos. El extractor cambia a Colima automáticamente si PROFECO empieza a registrarla, y el tablero lo avisa.
- **Open Food Facts por código de barras.** Su buscador prohíbe a los robots en robots.txt; las páginas de cada producto sí están permitidas. Por eso el dueño da el código de barras y el sistema lee solo esa página.
- **Fotos propias sin ubicación.** A las fotos que sube el dueño se les quita el EXIF (puede traer el GPS del celular) y no se suben al repositorio.
- **APIs públicas documentadas.** Overpass y Open-Meteo bloquean `/api/` en robots.txt para rastreadores, pero son APIs hechas para programas. El equipo decidió seguir sus términos de uso para esos dos hosts y lo dejó documentado; cualquier otro sitio sigue sujeto a robots.txt sin excepción.

El detalle por fuente (base legal, licencia, riesgos, sesgos y mitigación) está en `docs/etica-datos.md`.

## 3. Limpieza y preparación

### 3.1 Puerta de calidad

Cada renglón de ventas pasa un esquema Pandera antes de entrar a plata:

| Regla | Qué rechaza |
|---|---|
| Ticket con formato `T` + 7 dígitos | Identificadores mal capturados |
| Hora entre 6 y 23 | Ventas con el reloj mal (de madrugada) |
| Piezas entre 1 y 50 | Dedazos en la cantidad |
| Precio entre $0.50 y $2,000; costo mayor que 0 | Precios imposibles |
| Forma de pago "contado" o "fiado" | Valores fuera de catálogo |
| Precio ≥ costo | Ventas por debajo del costo (precio capturado mal) |

Lo que falla va a `data/cuarentena/` con su motivo. Con la demostración base la cuarentena queda en **0**, porque el generador respeta las reglas por construcción. En la demo en vivo (`python -m demo.caja_del_dia`) llega un día nuevo con tres tickets malos a propósito y los tres se apartan con su motivo: `hora_fuera_de_horario`, `piezas_fuera_de_rango` y `vende_abajo_del_costo`.

### 3.2 Linaje y trazabilidad

Cada fila de oro conserva `fuente`, `archivo_bronce` y `capturado_utc`. Con `python -m pipeline.linaje <tabla> <fila>` se rastrea hasta su archivo de bronce y se **vuelve a calcular el SHA-256**; si no coincide con el guardado al capturar, el comando falla con "LINAJE ROTO". `docs/linaje.md` documenta seis ejemplos verificados, uno por fuente. Tras la auditoría, el clima que se une a ventas por día conserva su propio linaje (`clima_fuente`, `clima_archivo_bronce`, `clima_capturado_utc`).

### 3.3 Preparación de los precios de mercado

Comparar precios de PROFECO con los de la tienda exigió reglas explícitas, escritas en `pipeline/precios.py`:

- **Misma cantidad.** Cada precio se lleva a la presentación que vende la tienda (un jugo de 946 ml se lleva a 1 L; un paquete de 12 latas, a una lata).
- **Tamaños parecidos.** Se descartan presentaciones de menos de 0.4 o más de 2.6 veces el tamaño de la tienda: un garrafón o un paquete de 24 rollos saldrían más baratos por unidad y la comparación no sería justa.
- **Precios atípicos.** Se descartan los que están por debajo de 0.35 o arriba de 3 veces la mediana del producto, como errores de captura.
- **Marcas propias señaladas.** Great Value, Aurrera o Precíssimo son alternativas válidas, pero el ahorro al surtir se calcula contra la **marca comercial** más barata, porque la marca propia es otro producto.
- **Desempate estable.** Con dos ofertas al mismo precio gana la que va antes por cadena, tienda, marca y presentación; sin esto el resultado cambiaba entre máquinas.

### 3.4 Optimización medida del pipeline

En E3 se aplicaron cuatro cambios al pipeline, sin cambiar ningún resultado:

| Cambio | Efecto medido |
|---|---|
| Leer los tickets con el motor de pyarrow | Lectura 3.7 veces más rápida |
| Columnas de texto repetido (`producto`, `categoria`, `forma_pago`, `evento`) como `category` | Memoria de la plata de 29.3 a 9.8 MB |
| Venta a fiado con una columna vectorizada en lugar de una función por grupo | 0.508 s a 0.046 s (11 veces) |
| Plata de ventas en Parquet con compresión snappy | Escritura 14 veces más rápida; 18.6 MB a 1.1 MB en disco |

Con 10 réplicas por versión en la misma máquina, el pipeline completo pasó de **1.437 s a 0.458 s** (−68.1 %) y de **35.0 a 26.8 MB** de memoria (−23.4 %). La prueba de **no regresión** comprueba en cada cambio que las tablas de oro siguen idénticas a la base.

![Comparativa del tiempo del pipeline antes y después de la optimización (10 réplicas por versión).](../laboratorio/resultados/comparativa_E3.png)

## 4. Análisis y sus supuestos

Todas las cifras de esta sección salen de la demostración sintética. Cada análisis se reproduce con un comando (`docs/analisis/README.md`).

### 4.1 Pronóstico de venta a 14 días

- **Caracterización.** Descomposición **multiplicativa**: la amplitud semanal crece con el nivel (correlación media-desviación r = 0.43) y deja menos residuo que la aditiva.
- **Estacionariedad.** Dickey-Fuller aumentada: estadístico −4.90, p = 0.00004; la serie es estacionaria. La autocorrelación tiene picos en 7, 14, 21 y 28 días (ciclo semanal).
- **Modelos.** Suavizamiento simple, Holt, Holt-Winters multiplicativo, SARIMA, SARIMAX y regresión con calendario, evaluados en 28 días que el modelo no vio.

| Modelo | MAE | RMSE | MAPE | Ljung-Box p |
|---|---|---|---|---|
| Suavizamiento simple | $1,440 | $1,569 | 17.4 % | < 0.001 |
| Holt-Winters multiplicativo | $680 | $951 | 7.4 % | < 0.001 |
| SARIMA (2,1,2)(1,0,1)₇ | $710 | $880 | 8.6 % | 0.001 |
| SARIMAX (mismo orden + calendario) | $463 | $552 | 5.6 % | 0.0007 |
| **Regresión con calendario (elegido)** | **$494** | **$588** | **6.1 %** | **0.36** |

**Criterio de selección y supuesto clave.** Gana el menor RMSE **entre los modelos cuyos residuos son ruido blanco** (Ljung-Box). El SARIMAX tiene el error más bajo, pero sus residuos conservan un patrón y su intervalo de confianza no sería creíble. La regresión con día de la semana, quincena y eventos pasa la prueba con apenas $36 más de error al día. El clima no mejoró el pronóstico.

![Comparación de los modelos de pronóstico en los 28 días de prueba.](../laboratorio/resultados/pronostico_comparacion.png)

### 4.2 Experimento factorial (E2)

- **Diseño.** 2³ sobre el propio pipeline: número de procesos, tipo de dato en la lectura y formato de archivo; 3 réplicas en orden aleatorio, con **bloque por máquina** (nube y PC).
- **Dos factores con interacción** y comparación del **2⁴ completo (16 corridas) contra el 2⁴⁻¹ fraccionado** con D = ABC (8 corridas, 50 % de ahorro), con sus alias identificados.
- **Supuestos.** Al mezclar máquinas los residuos dejaron de ser normales; se corrigió modelando el **logaritmo** del tiempo.
- **Confirmación.** La mejor combinación, corrida 5 veces, mejoró el tiempo **81.2 %** (p = 8.6 × 10⁻⁸).

### 4.3 Análisis multivariado

- **Normalidad multivariada.** Mardia y Henze-Zirkler **rechazan** la normalidad sobre 7 variables diarias; la causa es una mezcla de regímenes (días normales, fin de semana, quincena).
- **Componentes principales** (variables estandarizadas): CP1 **volumen del día** 61.1 %, CP2 **clima** 20.4 %, CP3 **crédito** 9.7 %.
- **MANOVA de dos factores** (fin de semana × quincena) sobre tickets, ganancia y fiado. Como no hay normalidad multivariada y Box M da p = 0.017, se lee la **traza de Pillai**, la más robusta. La interacción es significativa (p = 0.006): fin de semana y quincena se potencian.

![Biplot de componentes principales: volumen del día, clima y crédito.](../laboratorio/resultados/multivariado_pca_biplot.png)

### 4.4 Hallazgos para el dueño

1. **El fin de semana y la quincena se potencian.** Un fin de semana de quincena deja $2,941 de ganancia contra $1,975 de un día normal entre semana (+49 %), más de lo que darían los dos efectos por separado.
2. **La venta se pronostica con 6 % de error** usando solo el calendario.
3. **El fiado tiene vida propia:** forma su propio componente (CP3) y hay que vigilarlo aparte de la venta.
4. **Precios contra el mercado:** la tienda está más de 5 % arriba de la mediana de PROFECO en 11 de 21 productos comparables; surtiendo con la marca comercial más barata, el ahorro posible es de unos $24,800 al mes con las ventas de los últimos 30 días.

**Incertidumbre.** Todo sale de datos simulados. El primer paso con un cliente real es correr estos mismos comandos sobre sus tickets y comprobar si los hallazgos se sostienen.

## 5. Sistema de calidad

### 5.1 Verificación automática

| Control | Qué comprueba |
|---|---|
| 82 pruebas (`pytest`; 78 locales y 4 de no regresión que se activan en CI) | Puerta de calidad, linaje, unión espacial, extractores sin red, precios, buscador, fotos, tablas de oro contra el contrato y apertura de cada vista del tablero |
| No regresión en CI | Genera la capa oro de la base `23db671` y la del cambio actual, cada una en su copia, y exige que las tablas comunes coincidan |
| `ruff` | Estilo y errores estáticos en todo el código |
| `pip-audit` y gitleaks | Vulnerabilidades conocidas en dependencias y secretos en el historial |
| Bitácora de captura | Cada ejecución de un extractor registra inicio, fin, estado y registros, para medir disponibilidad |

### 5.2 Normas y procesos

- **ISO/IEC 25010** (calidad del producto). Métricas definidas y medidas para adecuación funcional, eficiencia de desempeño, compatibilidad, usabilidad, fiabilidad, seguridad, mantenibilidad y portabilidad (`docs/calidad/iso25010.md`).
- **ISO/IEC 25012** (calidad del dato) sobre el dataset publicado (`docs/calidad/iso25012-dataset.md`):

| Característica | Resultado |
|---|---|
| Exactitud | 1,295 de 1,295 filas reconciliadas con los agregados de bronce |
| Completitud | 684 de 684 días con ambos campos de clima; 0 nulos en campos obligatorios |
| Consistencia | 0 llaves duplicadas; las tres tablas de venta coinciden en piezas, venta y ganancia |
| Credibilidad | 1,295 de 1,295 filas con linaje `pos_demo` y 0 con origen de venta real |
| Actualidad | 15 días entre la última venta y la evaluación |
| Conformidad | 5 de 5 archivos en UTF-8 con columnas y filas según el manifiesto |

- **Plan SQA** (`docs/plan-sqa.md`): responsables, revisiones, pruebas y tratamiento de defectos.
- **MoProSoft y CMMI** (`docs/calidad/autoevaluacion-moprosoft-cmmi.md`): autoevaluación de prácticas de gestión y operación. La brecha principal es ligar cada evidencia al SHA de entrega y conservar el seguimiento en cada hito; la validación con el usuario queda pendiente de la visita al cliente.
- **PSP** (`docs/calidad/retrospectiva-psp-jose-rey.md` y `calidad/tiempo-*.csv`, `calidad/defectos-*.csv`): registro de tiempo y defectos por integrante.

### 5.3 Dataset publicado y datasheet

`data/publicado/` contiene cinco tablas agregadas (1,295 filas) con licencia **CC BY 4.0**, README y manifiesto. El datasheet (`docs/E3/datasheet.md`) declara en composición y en usos no recomendados que **las ventas son sintéticas**. No se publican los fiados por cliente (minimización de datos) ni la competencia (OpenStreetMap es ODbL, incompatible con CC BY 4.0). El publicador se niega a publicar si alguna fila trae ventas reales.

## 6. Resultados de la auditoría

### 6.1 Auditoría recibida

El equipo de Elías Meléndez Guzmán auditó la etiqueta `e3` con criterios de ISO/IEC 25010 y 25012 y encontró **6 hallazgos (3 de severidad alta)**. Los seis están **cerrados**, cada uno con su prueba (`docs/calidad/cierre-auditoria-E3.md`):

| # | Hallazgo | Severidad | Cierre |
|---|---|---|---|
| 1 | README desactualizado y sin versión de Python | Baja | README con E2, E3 y E4 y requisito de Python 3.11 o más |
| 2 | La no regresión se omitía por defecto y el CI no la corría | Alta | Paso nuevo en CI que genera ambas versiones y corre las comparaciones |
| 3 | Los comandos de la optimización medían el mismo código | Media | Instrucciones con los commits exactos; el benchmark guarda el commit y las versiones de pandas y pyarrow |
| 4 | Al unir el clima a ventas por día se perdía su linaje | Alta | Columnas de linaje propias del clima, también en el dataset publicado |
| 5 | El publicador aceptaba ventas reales y seguía declarando datos sintéticos | Alta | La publicación se bloquea si alguna fila no es `pos_demo` |
| 6 | Si faltaba una tabla, publicaba igual y dejaba un CSV viejo | Media | Exige las cinco tablas y arma el paquete en una carpeta temporal antes de reemplazar |

Los dos hallazgos más serios (4 y 5) eran de **credibilidad del dato**, no de código que falla: las pruebas pasaban, pero no comprobaban lo que el dataset promete.

### 6.2 Auditoría realizada

El equipo auditó al Observatorio del Aguacate (etiqueta `e4`) y documentó **7 hallazgos: 1 crítico, 3 mayores y 3 menores**, además de 6 controles satisfactorios (`docs/calidad/auditoria-cruzada-E3.md`). El crítico: su integración continua fallaba en las 14 corridas desde E3 por imports sin usar, así que sus pruebas y su pipeline nunca llegaban a correr. Por política de seguridad no se ejecutó código del repositorio auditado; cada hallazgo indica cómo reproducirlo.

## 7. Lecciones aprendidas

1. **Un dato que no se puede rastrear no se puede defender.** Guardar el archivo crudo con su SHA-256 y llevar el linaje hasta cada fila de oro permitió responder "¿de dónde sale este número?" con un comando.
2. **Que las pruebas pasen no significa que el dato sea creíble.** La auditoría externa encontró problemas de linaje y de publicación que ninguna prueba cubría. Ahora hay pruebas que verifican lo que el dataset promete.
3. **robots.txt no basta; hay que leer los términos de uso.** Soriana permite la búsqueda en robots.txt pero prohíbe la extracción en sus términos. Y un dato abierto no siempre cubre la zona que necesitas: PROFECO no tiene Colima.
4. **Comparar exige reglas escritas.** Para que "estás 53 % arriba del mercado" sea justo hubo que llevar precios a la misma cantidad, descartar tamaños y atípicos y separar marcas propias.
5. **Una optimización no se presume, se prueba.** Con réplicas, prueba pareada e intervalo de confianza, y validando el instrumento: `tracemalloc` inflaba el tiempo 6.1 veces y la primera línea base era falsa.
6. **El modelo con menor error no siempre es el mejor.** El SARIMAX tenía el RMSE más bajo, pero sus residuos tenían patrón; el elegido pasa Ljung-Box con un error casi igual.
7. **Declarar los datos sintéticos es una fortaleza.** Ninguna tienda compartió sus tickets en frío. Decirlo en el tablero, el datasheet y cada documento hizo creíble el resto y dejó el método listo para datos reales.
8. **Los empates y el punto flotante también son calidad.** Un ordenamiento inestable cambiaba "la cadena más barata" entre máquinas; el último decimal de una suma cambia según la computadora. Ambos se detectaron al integrar.

### Limitaciones y siguientes pasos

- Cargar las ventas reales de la tienda piloto y repetir los análisis.
- Confirmar las coordenadas de la tienda para que la competencia a 500 m deje de estar en cero.
- Medir la usabilidad con el dueño (tareas completadas en el tablero).
- Redondear los importes de la capa oro a centavos para que los archivos sean idénticos en cualquier máquina.

<div class="salto"></div>

## Anexo A · Cómo reproducirlo

```
pip install -r requirements-dev.txt
python -m pipeline.ejecutar               # bronce -> plata -> oro
python -m pytest -q && ruff check .       # 78 pruebas locales (+4 en CI) y estilo
python -m pipeline.linaje data/oro/comparativo_precios.csv 0
python -m laboratorio.pronostico          # pronóstico
python -m laboratorio.multivariado        # PCA y MANOVA
python -m demo.caja_del_dia               # demo: llega un día nuevo con 3 tickets malos
streamlit run tablero/app.py              # tablero
python docs/generar_reporte_pdf.py        # este reporte
```

## Anexo B · Uso de IA generativa

| Integrante | Herramienta | Para qué |
|---|---|---|
| Ángel | Claude | Scripts de análisis, medición, instalador y demo; borradores de documentos |
| Julio | Claude (Claude Code) | Extractor y comparación de precios de PROFECO, tablero, catálogo con fotos, pruebas, contrato de la capa oro y borrador de este reporte |
| José Rey | Codex (ChatGPT) | Pruebas de oro y no regresión, métricas, ISO 25012, MoProSoft/CMMI y PSP |

Cada integrante revisó, corrió y puede explicar su parte. Las cifras de este reporte salen de correr los scripts del repositorio.
