# Contrato de la capa oro · AbarrotesPOS (E3, tarea J1)

Responsable: Julio Alberto Orozco Téllez (Ingeniería de Datos). Fecha: 30-nov-2026.

**Para qué sirve:** dice qué tablas deja `python -m pipeline.ejecutar` en `data/oro/`, con qué columnas, qué llave las identifica y qué reglas deben cumplir. Calidad escribe las pruebas contra este documento (`tests/test_oro.py`, `tests/test_no_regresion.py`); si el pipeline cambia una columna o una regla, se actualiza aquí primero.

**Cómo se generan:** `oro()` en `pipeline/ejecutar.py` (tablas de ventas), `pipeline/geo.py` (competencia) y `pipeline/precios.py` (precios de mercado). Todo lo de ventas sale de `data/plata/ventas.parquet`.

## Convenciones

- **Formato:** CSV en UTF-8, separador coma, encabezados en la primera fila. La capa oro se queda en CSV porque el tablero, el rastreo de linaje y las mediciones de Calidad la leen así; la plata de ventas va en Parquet (ver `docs/E3/optimizacion.md`).
- **Importes** en pesos mexicanos (MXN), sin símbolo y sin redondear a centavos.
- **Fechas:** `AAAA-MM-DD` (día), `AAAA-MM` (mes) y fecha-hora ISO 8601 con zona UTC en `capturado_utc`.
- **Vacío no es error en `evento`:** una celda vacía significa "día normal" (pandas la lee como `NaN`).
- **Linaje:** toda tabla trae `fuente`, `archivo_bronce` y `capturado_utc`; con ellas una fila se rastrea hasta su archivo de bronce y su SHA-256 (`python -m pipeline.linaje <tabla> <fila>`).
- **Ventas sintéticas:** mientras `fuente = pos_demo`, las ventas son de demostración (semilla 42), no de la tienda real.

## Qué pidió la entrega y qué tabla lo responde

| Pregunta de negocio (TAREAS E3) | Tabla de oro | Estado |
|---|---|---|
| Ventas por día | `ventas_diarias` | Lista |
| Ventas por producto | `ventas_producto_mes` | Lista |
| Margen por producto | `margen_por_producto` | Lista |
| Efecto de evento / clima | `ventas_por_evento` (eventos) y `temp_max_c`, `lluvia_mm` en `ventas_diarias` (clima) | Lista; el clima va como columna, no como tabla aparte |
| Competencia a 500 m | `competencia_tienda_piloto` | Lista (0 filas hasta tener las coordenadas reales de la tienda) |
| Rotación de inventario | — | **No se genera:** el punto de venta no registra existencias ni compras al proveedor, y sin inventario no hay rotación real. Lo más cercano son las piezas por mes de `ventas_producto_mes`. Se agrega cuando el sistema registre entradas de mercancía |

Además hay cuatro tablas que no pidió la lista pero ya existen y se mantienen: `fiados_por_cliente`, `ventas_por_dia_semana`, `comparativo_precios` y `precios_por_cadena`.

## Tablas

Las columnas de linaje (`fuente`, `archivo_bronce`, `capturado_utc`; texto, sin nulos) se omiten en cada tabla para no repetirlas, salvo donde tienen una excepción.

### 1. `ventas_diarias.csv` — una fila por día

**Llave:** `fecha` (única). **Filas hoy:** 684 (2025-01-01 a 2026-11-15).

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `fecha` | fecha `AAAA-MM-DD` | no | única |
| `evento` | texto | sí (= día normal) | vacío, `cabalgata`, `fiestas_charrotaurinas`, `navidad` |
| `tickets` | entero | no | > 0 |
| `piezas` | entero | no | > 0 |
| `venta` | decimal | no | > 0 |
| `ganancia` | decimal | no | 0 ≤ `ganancia` ≤ `venta` |
| `venta_fiado` | decimal | no | 0 ≤ `venta_fiado` ≤ `venta` |
| `dia_semana` | texto | no | `Monday` … `Sunday` (nombre en inglés de pandas) |
| `temp_max_c` | decimal (°C) | sí | vacío si Open-Meteo no cubre ese día |
| `lluvia_mm` | decimal (mm) | sí | igual que `temp_max_c` |
| `clima_fuente` | texto | sí | `open_meteo`; vacío cuando no hay clima ese día. Linaje del clima, aparte del de ventas (auditoría cruzada, H4) |
| `clima_archivo_bronce` | texto | sí | archivo de Open-Meteo en bronce del que salen `temp_max_c` y `lluvia_mm` |
| `clima_capturado_utc` | texto ISO 8601 | sí | fecha de captura de ese archivo |

### 2. `ventas_producto_mes.csv` — una fila por producto y mes

**Llave:** `mes` + `producto`. **Filas hoy:** 575 (25 productos × 23 meses; el último mes llega al día 15).

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `mes` | texto `AAAA-MM` | no | |
| `producto` | texto | no | uno de los 25 del catálogo |
| `categoria` | texto | no | `basicos`, `bebidas`, `botanas`, `lacteos`, `limpieza`, `panaderia` |
| `piezas` | entero | no | > 0 |
| `venta` | decimal | no | > 0 |
| `ganancia` | decimal | no | 0 ≤ `ganancia` ≤ `venta` |

### 3. `margen_por_producto.csv` — una fila por producto (todo el periodo)

**Llave:** `producto`. **Filas hoy:** 25. Ordenada de mayor a menor `ganancia`.

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `producto` | texto | no | único |
| `categoria` | texto | no | igual que en `ventas_producto_mes` |
| `piezas` | entero | no | > 0 |
| `tickets` | entero | no | > 0 |
| `venta` | decimal | no | > 0 |
| `ganancia` | decimal | no | 0 ≤ `ganancia` ≤ `venta` |
| `margen_pct` | decimal | no | `round(ganancia / venta × 100, 2)` |

### 4. `ventas_por_evento.csv` — una fila por tipo de evento

**Llave:** `evento` (la fila con `evento` vacío es la de días normales). **Filas hoy:** 4.

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `evento` | texto | sí (una fila: días normales) | único |
| `dias` | entero | no | > 0 |
| `venta_total` | decimal | no | suma de `venta` de esos días |
| `venta_promedio_dia` | decimal | no | `venta_total / dias`, redondeado a 2 decimales |
| `ganancia_total` | decimal | no | suma de `ganancia` de esos días |

### 5. `ventas_por_dia_semana.csv` — una fila por día de la semana

**Llave:** `dia_semana`. **Filas hoy:** 7.

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `dia_semana` | texto | no | `Monday` … `Sunday`, cada uno una vez |
| `dias` | entero | no | > 0 |
| `venta_promedio` | decimal | no | promedio de `venta` de esos días, 2 decimales |
| `ganancia_promedio` | decimal | no | promedio de `ganancia` de esos días, 2 decimales |

### 6. `fiados_por_cliente.csv` — una fila por cliente a crédito

**Llave:** `cliente_fiado`. **Filas hoy:** 40. **No se publica** (ver datasheet: minimización de datos).

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `cliente_fiado` | texto | no | clave anónima `F` + 3 dígitos; nunca nombre ni teléfono |
| `compras` | entero | no | > 0 |
| `adeudo_bruto` | decimal | no | > 0; es lo vendido a fiado, sin descontar pagos |

### 7. `competencia_tienda_piloto.csv` — una fila por tienda a menos de 500 m

**Llave:** `osm_id`. **Filas hoy:** 0, porque las coordenadas de la tienda piloto son aproximadas (la tienda de OpenStreetMap más cercana queda a 568 m). **No se publica** (OpenStreetMap es ODbL).

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `osm_id` | texto `node/…`, `way/…` | no | único |
| `nombre` | texto | no | `(sin nombre)` si OSM no lo trae |
| `giro` | texto | no | etiqueta `shop` de OSM |
| `lat`, `lon` | decimal (grados) | no | |
| `distancia_m` | decimal (m) | no | ≤ `radio_m`; ordenada de menor a mayor |
| `radio_m` | entero | no | 500 |
| `tienda_piloto` | texto | no | nombre de la tienda piloto |
| `coordenadas_piloto_confirmadas` | booleano | no | `False` mientras las coordenadas sean aproximadas |

### 8. `comparativo_precios.csv` — una fila por producto de la tienda contra PROFECO

**Llave:** `producto`. **Filas hoy:** 25, de las cuales 21 tienen equivalente en PROFECO.

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `producto`, `categoria` | texto | no | los 25 del catálogo |
| `tu_precio`, `tu_costo` | decimal | no | último precio y costo de la tienda; `tu_costo` ≤ `tu_precio` |
| `piezas_mes` | entero | no | piezas vendidas en los últimos 30 días |
| `equivalente` | texto | sí | qué producto de PROFECO se comparó; vacío si no hay equivalente |
| `ofertas`, `tiendas` | entero | sí | cuántos precios y tiendas se compararon |
| `mercado_mediana`, `mercado_min`, `mercado_max` | decimal | sí | precio llevado a la misma cantidad que vende la tienda; `min` ≤ `mediana` ≤ `max` |
| `mejor_tienda`, `mejor_cadena`, `mejor_marca`, `mejor_presentacion` | texto | sí | la oferta más barata (puede ser marca propia) |
| `mejor_marca_propia` | booleano | sí | si la más barata es marca propia de la cadena |
| `mejor_precio_real` | decimal | sí | precio de esa oferta tal como lo registró PROFECO |
| `comercial_tienda`, `comercial_cadena`, `comercial_marca`, `comercial_presentacion` | texto | sí | la marca comercial más barata |
| `comercial_precio` | decimal | sí | su precio llevado a la misma cantidad |
| `diferencia_pct` | decimal | sí | `round((tu_precio / mercado_mediana − 1) × 100, 1)` |
| `ahorro_por_pieza` | decimal | sí | `tu_costo − comercial_precio` (negativo: tu costo ya es menor) |
| `ahorro_mes` | decimal | sí | `max(ahorro_por_pieza, 0) × piezas_mes` |
| `fecha_precios` | fecha | sí | fecha más reciente de los precios comparados |
| `zona` | texto | sí | zona de PROFECO usada (hoy: zona metropolitana de Guadalajara) |
| `fuente`, `archivo_bronce`, `capturado_utc` | texto | sí | **excepción de linaje:** vacías en los 4 productos sin equivalente (hielo, dulces, galletas y papas), porque no salen de ningún archivo de PROFECO |

Regla: las columnas que admiten nulos están vacías **solo** en esos 4 productos.

Regla de desempate: si dos ofertas cuestan lo mismo, la "más barata" es la que va antes por `cadena_comercial`, luego `nombre_comercial`, `marca` y `presentacion` (orden alfabético, ordenamiento estable). Así el resultado no cambia entre máquinas (defecto 5 de E3).

### 9. `precios_por_cadena.csv` — una fila por cadena comercial

**Llave:** `cadena_comercial`. **Filas hoy:** 14. Ordenada de menor a mayor `indice`.

| Columna | Tipo | Nulos | Regla |
|---|---|---|---|
| `cadena_comercial` | texto | no | único |
| `productos` | entero | no | productos de la tienda que la cadena tiene |
| `indice` | decimal | no | 100 = mediana del mercado; 90 = 10 % más barata en promedio |
| `mas_barata_en` | entero | no | en cuántos productos tiene la oferta más barata (con la regla de desempate de la tabla 8); la suma de todas las cadenas da 21 |
| `tiendas` | entero | no | sucursales de la cadena con precios |

## Reglas entre tablas (cuadres)

Se comprobaron el 30-nov-2026 sobre los datos del repositorio; cualquier optimización debe seguir cumpliéndolas **al centavo**.

| # | Regla | Valor hoy |
|---|---|---|
| C1 | Suma de `venta` en `ventas_diarias` = en `ventas_producto_mes` = en `margen_por_producto` = `venta_total` en `ventas_por_evento` = Σ `piezas × precio_unitario` en plata | $6,114,600.00 |
| C2 | Suma de `ganancia` en `ventas_diarias` = en `margen_por_producto` = Σ `piezas × (precio_unitario − costo_unitario)` en plata | $1,522,863.30 |
| C3 | Suma de `piezas` en `ventas_diarias` = en `margen_por_producto` = Σ `piezas` en plata | 264,785 |
| C4 | Suma de `venta_fiado` en `ventas_diarias` = suma de `adeudo_bruto` en `fiados_por_cliente` | $490,128.00 |
| C5 | Suma de `dias` en `ventas_por_evento` = suma de `dias` en `ventas_por_dia_semana` = filas de `ventas_diarias` | 684 |

## Lo que no se promete

- Que las cifras de ventas sean reales: hoy son sintéticas (`pos_demo`, semilla 42).
- Que `competencia_tienda_piloto` tenga filas: depende de las coordenadas reales de la tienda.
- Que los precios de PROFECO sean de Colima: PROFECO no registra precios en Colima; se usa la zona metropolitana de Guadalajara.
