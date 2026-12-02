# Declaración de ética y legalidad de datos · AbarrotesPOS

Responsable: Julio Alberto Orozco Téllez (Ingeniería de Datos). Versión E2: 23-nov-2026.

Marco general: Ley Federal de Protección de Datos Personales en Posesión de los Particulares (LFPDPPP). Regla del proyecto: cero datos personales; scraping con robots.txt, User-Agent honesto y ≥ 1 s entre peticiones.

| Fuente | Base legal de uso | Términos / licencia | Riesgos de privacidad | Sesgos conocidos | Mitigación |
|---|---|---|---|---|---|
| Ventas del POS de la tienda piloto (`pos_cliente`) | Consentimiento informado del dueño del negocio, por escrito, para usar sus ventas solo para su tablero. Se pide en la visita (J7); **sin consentimiento no se carga ninguna venta real** y el sistema sigue con `pos_demo` | Datos propiedad del cliente; uso exclusivo para su tablero | Los fiados identifican a vecinos | Una sola tienda: no representa a todas | Fiados con clave anónima (F001…), nunca nombres ni teléfonos; no se publican tickets, solo agregados |
| Ventas de demostración (`pos_demo`) | Generadas por el equipo (sin personas) | Propias | Ninguno | Los supuestos (quincena +20 %, fin de semana +25 %, cabalgata ×1.8) son hipótesis del equipo | Se marcan como demo en oro y en el tablero; se reemplazan con datos reales |
| Open-Meteo | Datos abiertos | Datos CC BY 4.0 (atribución). La API gratuita es solo para uso no comercial: mientras sea proyecto escolar se usa gratis; **si el sistema se renta, se contrata el plan comercial de Open-Meteo** o se cambia a datos del SMN/CONAGUA | Ninguno | Modelo de reanálisis, no estación en la tienda | Se cita la fuente; se compara con estación SMN si hay dudas |
| OpenStreetMap (Overpass) | Datos abiertos; la consulta respeta robots.txt y la política de uso de Overpass (una consulta por captura, pausa ≥ 2 s) | ODbL 1.0: atribución y compartir igual las bases derivadas (`competencia_tienda_piloto.csv` se publica bajo ODbL con la atribución "© colaboradores de OpenStreetMap" que ya muestra el tablero) | Algunas etiquetas traen teléfono/correo/sitio | Cobertura incompleta: muchas tienditas de barrio no están mapeadas | Se eliminan las etiquetas de contacto antes de bronce (`ETIQUETAS_PROHIBIDAS`); se contrasta con DENUE |
| INEGI DENUE (alternativa; no se usa en E2 porque OSM respondió) | Información pública de interés nacional | Términos de libre uso de INEGI; token personal | Trae teléfono y correo de negocios (a veces de personas físicas) | Actualización periódica; negocios informales no aparecen | Se descartan teléfono, correo y razón social de personas físicas en bronce; token en GitHub Secrets |
| PROFECO "Quién es Quién en los Precios" (`profeco_qqp`, J6) | Datos abiertos que PROFECO publica para comparar precios. Se descarga el archivo del año desde su portal (`datos.profeco.gob.mx`, sin robots.txt: se permite) con User-Agent honesto y pausa de 2 s, una vez por semana | Términos de Libre Uso MX (datos.gob.mx): uso libre citando la fuente; el tablero cita "PROFECO, Quién es Quién en los Precios" | Ninguno: son precios de establecimientos, no de personas | **PROFECO no registra precios en Colima** (revisado 27-nov-2026 en las 20 quincenas de 2026): se usa la zona metropolitana de Guadalajara, la más cercana con datos. Solo cadenas y mercados encuestados, no tienditas de barrio | El tablero avisa que los precios son de Guadalajara; si PROFECO empieza a registrar Colima, el extractor la toma sola (`QQP_ZONAS`). Se señalan las marcas propias de las cadenas y el ahorro se mide contra marcas comerciales |
| Open Food Facts · fotos de productos (`openfoodfacts`) | Base de datos abierta de productos. Se lee la página pública de cada producto (`/product/<código de barras>`), que su robots.txt permite (solo prohíbe `/api`, `/cgi` y `/facets`), con User-Agent honesto y pausa de 2 s. **No se usa su buscador** (`search.openfoodfacts.org`) porque su robots.txt prohíbe todo a los robots: el dueño da el código de barras de cada producto | Fotos CC BY-SA 3.0: atribución y compartir igual. El tablero muestra "Open Food Facts · CC BY-SA" con liga a la página del producto; las fotos **no** entran al dataset publicado CC BY 4.0 | Ninguno (fotos de empaques) | Solo hay foto si alguien la subió a Open Food Facts; puede ser de otra presentación o de otro país | El dueño puede reemplazarla con su propia foto, que siempre tiene prioridad |
| Fotos propias del dueño (`data/imagenes/locales/`) | Las sube el dueño desde el tablero | Suyas | Una foto de celular puede traer la ubicación GPS en su EXIF | — | Se quita el EXIF y se reduce a 800 px antes de guardarla (prueba `test_foto_propia_sin_ubicacion_y_reducida`); la carpeta está en `.gitignore`, así que no se sube al repositorio |
| Sitios de las cadenas (Soriana, Walmart, Chedraui, La Comer) — **no se usan** | — | Soriana prohíbe en sus términos "la utilización de tecnología para realizar la extracción [...] de cualquier información incluida en el SITIO"; La Comer bloquea todo en robots.txt y Walmart y Chedraui bloquean la búsqueda | — | — | Se usa PROFECO en su lugar. La API de `qqp.profeco.gob.mx` pide usuario y contraseña: tampoco se usa |

## Uso secundario y venta del sistema
Si el sistema se renta a otras tiendas, los datos de cada tienda solo los ve su dueño. No se venden ni se cruzan datos entre clientes sin su permiso por escrito.

## robots.txt y APIs públicas (decisión del equipo, 23-nov-2026)
Al correr la captura, Overpass y Open-Meteo respondieron que su `robots.txt` no permite las rutas `/api/`. Ese archivo está dirigido a **rastreadores web** (buscadores que recorren páginas); las dos son **APIs públicas documentadas para consumo por programa**. Decisión: para esos dos hosts (`APIS_CON_TERMINOS` en `extractores/config.py`) se siguen sus **términos de uso** en lugar de `robots.txt`: User-Agent con contacto, pausa ≥ 1.5 s, una sola consulta por captura y la liga a los términos en cada `.meta.json`. **Cualquier otro sitio sigue sujeto a `robots.txt` sin excepción** (prueba `test_api_con_terminos_pasa_y_sitio_comun_respeta_robots`).

## Ubicación de la tienda piloto
Las coordenadas de `extractores/config.py` son las del **local comercial** (dato público: cualquiera lo ve en la calle y en Google Maps), no del domicilio de una persona. Se toman con permiso del dueño en la visita; si el dueño no quiere que aparezca su tienda en el mapa del repositorio público, se redondean a 3 decimales (~100 m).

## Linaje y auditoría
Cada fila de `data/oro/` trae `fuente`, `archivo_bronce` y `capturado_utc`. Con `python -m pipeline.linaje <archivo_oro> <fila>` se comprueba que el SHA-256 del archivo de bronce coincide con su `.meta.json` (ver [linaje.md](linaje.md)).

## Uso de IA generativa
Se usó Claude (Anthropic) para escribir `pipeline/geo.py`, `pipeline/linaje.py`, el mapa del tablero y el borrador de este documento. Julio revisó, corrió y puede explicar cada parte.

En la parte de precios de mercado (J6, 27-nov-2026) también se usó Claude para:
- revisar el robots.txt y los términos de uso de Soriana, Walmart, Chedraui, La Comer y PROFECO, y escoger la fuente que sí se puede usar (los datos abiertos de PROFECO);
- escribir el extractor (`extractores/precios_profeco.py`), la comparación con los precios de la tienda (`pipeline/precios.py`) y sus pruebas;
- diseñar la sección Precios del tablero, el dibujo de cada producto (`tablero/productos.py`) y el buscador que tolera errores de dedo (`tablero/buscador.py`, búsqueda léxica con distancia de Damerau-Levenshtein).

Las decisiones de qué es comparable (equivalencias de productos, rango de tamaños, precios atípicos, marcas propias) están escritas en `pipeline/precios.py` para poder defenderlas.
