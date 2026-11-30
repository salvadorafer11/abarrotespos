# Datasheet — Dataset AbarrotesPOS

*Ficha técnica estandarizada, siguiendo el formato **Datasheets for Datasets** (Gebru et al.).*

| | |
|---|---|
| **Nombre** | Dataset AbarrotesPOS — ventas de tienda de abarrotes |
| **Versión** | 1.0 (E3) · generado el 30 de noviembre de 2026 |
| **Ubicación** | `data/publicado/` del repositorio |
| **Licencia** | **CC BY 4.0** (ver `data/publicado/LICENSE`) |
| **Tamaño** | 5 tablas · 1,295 filas en total |
| **Periodo cubierto** | 1 de enero de 2025 — 15 de noviembre de 2026 |
| **Responsables** | Equipo AbarrotesPOS — TecNM campus Colima |

> ### ⚠️ Advertencia principal
> **Las ventas de este dataset son sintéticas**, generadas por un simulador propio con
> semilla fija. **No son transacciones de un negocio real.** Esta advertencia se repite en
> el README del dataset y en la sección de usos no recomendados porque es la limitación que
> más puede inducir a error a quien lo reutilice.

---

## 1. Motivación

**¿Para qué se creó este dataset?**
Las tienditas de abarrotes en México operan casi siempre sin analítica: el dueño sabe cuánto
vendió en bruto, pero no qué producto le deja más ganancia, cómo le pega un evento local o
cuánto se le va en producto caducado. No existen datasets públicos de ventas a ese nivel de
detalle, porque son datos privados de negocios pequeños. Este dataset llena ese hueco con
datos **simulados pero realistas**, para que se pueda desarrollar y probar analítica de punto
de venta sin exponer información de ningún negocio real.

**¿Quién lo creó y con qué financiamiento?**
Equipo de estudiantes de Ingeniería Informática del TecNM campus Colima, como proyecto
integrador de tres materias (Ingeniería de Datos, Calidad de los Sistemas de Información y
Análisis Estadístico para Ciencia de Datos). **Sin financiamiento externo.**

**¿Qué hueco llena?**
Permite responder preguntas de negocio reales —qué producto deja más margen, qué días
conviene surtir, cuánto levanta un evento— sobre una estructura de datos equivalente a la de
una tienda real, de forma abierta y reproducible.

---

## 2. Composición

**¿Qué representa cada instancia?**
Cada tabla tiene su unidad de análisis. No hay filas a nivel de ticket individual en el
paquete publicado: todo está agregado.

| Tabla | Filas | Una fila es… | Columnas |
|---|---:|---|---|
| `ventas_diarias.csv` | 684 | un día (con su evento) | `fecha`, `evento`, `tickets`, `piezas`, `venta`, `ganancia`, `venta_fiado`, `dia_semana`, `temp_max_c`, `lluvia_mm` + linaje |
| `ventas_producto_mes.csv` | 575 | un producto en un mes | `mes`, `producto`, `categoria`, `piezas`, `venta`, `ganancia` + linaje |
| `margen_por_producto.csv` | 25 | un producto (todo el periodo) | `producto`, `categoria`, `piezas`, `tickets`, `venta`, `ganancia`, `margen_pct` + linaje |
| `ventas_por_evento.csv` | 4 | un tipo de evento | `evento`, `dias`, `venta_total`, `venta_promedio_dia`, `ganancia_total` + linaje |
| `ventas_por_dia_semana.csv` | 7 | un día de la semana | `dia_semana`, `dias`, `venta_promedio`, `ganancia_promedio` + linaje |

Las columnas de **linaje** (`fuente`, `archivo_bronce`, `capturado_utc`) están en todas las
tablas: con ellas cualquier cifra se rastrea hasta el archivo crudo que la originó y su
SHA-256.

**¿Cuántas instancias hay en total?** 1,295 filas, derivadas de **137,867 renglones de
ticket** simulados.

**¿Faltan datos?** Sí, y es esperado: las columnas de clima (`temp_max_c`, `lluvia_mm`)
quedan vacías en los días que la serie de Open-Meteo no cubre. Ninguna otra columna admite
nulos; la puerta de calidad manda a cuarentena cualquier fila que los traiga.

**¿Contiene datos confidenciales o que identifiquen personas?**
**No.** Las ventas son simuladas, y además:
- Los clientes fiados solo existían como claves anónimas (`F001`, `F002`…), nunca nombres,
  teléfonos ni direcciones — y **esa tabla no se publica** (ver sección 5).
- Los nombres y contactos que trae OpenStreetMap se eliminan en la extracción
  (`extractores/tiendas_osm.py`), y la tabla derivada tampoco se publica.

**¿Contiene datos que puedan resultar ofensivos o sensibles?** No. Son nombres de productos
de abasto (refresco, maíz, frijol, jabón) y cifras agregadas.

---

## 3. Proceso de recolección

**¿Cómo se obtuvo cada dato?**

| Fuente | Qué aporta | Cómo se obtuvo | Licencia de origen |
|---|---|---|---|
| **Simulador propio** (`pipeline/ventas_demo.py`) | las ventas | Generación con semilla fija 42 | Nuestra (CC BY 4.0) |
| **Open-Meteo** | `temp_max_c`, `lluvia_mm` | API de archivo histórico, una consulta por captura | CC BY 4.0 |
| **OpenStreetMap** (Overpass) | competencia en la zona | API pública | ODbL — **no publicado** |

**¿Cómo se simularon las ventas?** El generador reproduce patrones documentados del comercio
de abarrotes mexicano: **quincena +20 %**, **fin de semana +25 %**, **eventos locales ×1.8**
(p. ej. la cabalgata), y **8 % de ventas fiadas**. El catálogo son 25 productos de abasto con
precios y costos de mercado. La semilla fija hace la generación **100 % reproducible**: quien
corra el script obtiene exactamente el mismo dataset.

**¿En qué periodo se recolectó?** Las capturas de fuentes externas corrieron entre el 23 y el
29 de noviembre de 2026 (hay captura diaria automatizada). El periodo *simulado* va del
1-ene-2025 al 15-nov-2026.

**Consideraciones éticas y legales.** Las extracciones usan `User-Agent` honesto e
identificable, respetan `robots.txt` (y, en las dos APIs públicas hechas para consumo por
programa, sus términos de uso publicados), y dejan al menos 1 segundo entre peticiones. El
detalle está en `docs/etica-datos.md`.

---

## 4. Preprocesamiento y limpieza

**¿Qué se le hizo a los datos crudos?** Arquitectura medallion de tres capas:

1. **Bronce** — el archivo crudo tal cual llegó, comprimido, con un `.meta.json` que guarda su
   **SHA-256**. Nunca se modifica.
2. **Plata** — se normalizan tipos y fechas, se rellenan vacíos de texto, y se pasa por una
   **puerta de calidad** con esquema Pandera que verifica: formato del ticket (`T` + 7
   dígitos), hora dentro del horario (6–23), piezas entre 1 y 50, precio entre 0.5 y 2000,
   costo positivo, forma de pago válida, y la regla de negocio de que **nunca se vende por
   debajo del costo**. Lo que falla **no se corrige ni se borra: se aparta en cuarentena** con
   el motivo del rechazo.
3. **Oro** — agregaciones listas para negocio, conservando el linaje.

**¿Se conserva el dato crudo?** Sí, íntegro en bronce, con su SHA-256 verificable
(`python -m pipeline.linaje`).

**Resultado de la puerta en esta versión:** 137,867 filas aceptadas, **0 en cuarentena**
(esperable: los datos son sintéticos y el generador respeta las reglas por construcción).

---

## 5. Usos

### ✅ Usos recomendados

- **Aprender y enseñar** analítica de punto de venta: márgenes, estacionalidad, efecto de
  eventos, rotación.
- **Probar y comparar métodos** (modelos de pronóstico, tableros, pipelines) con un dataset
  realista, abierto y reproducible.
- **Demostraciones de producto** y prototipos de sistemas de punto de venta.
- **Pruebas de ingeniería de datos**: validación de esquemas, linaje, optimización.

### 🚫 Usos NO recomendados

- **Estimar el mercado real.** Las cifras son simuladas; no representan la venta real de
  ninguna tienda, colonia ni región. Cualquier conclusión sobre el mercado mexicano de
  abarrotes sacada de aquí sería **inválida**.
- **Tomar decisiones de negocio.** Ningún dueño debe surtir, fijar precios ni contratar con
  base en estos números.
- **Entrenar modelos que vayan a producción** sobre ventas reales. Los patrones son los que
  nosotros programamos, no los que existen: un modelo entrenado aquí aprendería nuestras
  reglas, no la realidad.
- **Estudios de comportamiento del consumidor.** No hay personas detrás de estos datos.
- **Inferir nada sobre crédito o fiado real.** La tabla de fiados no se publica, y el 8 %
  simulado es un parámetro que elegimos, no una medición.

### Qué se excluyó del paquete publicado y por qué

| Tabla | Motivo |
|---|---|
| `fiados_por_cliente` | Información de deuda por cliente. Aunque las claves son anónimas (`F001`…), no aporta al uso declarado y abriría riesgo de reidentificación si se cruzara con otra fuente. **Principio de minimización de datos.** |
| `competencia_tienda_piloto` | Se deriva de **OpenStreetMap (ODbL)**. Esa licencia obliga a compartir las obras derivadas bajo ODbL, así que **no puede redistribuirse dentro de un paquete CC BY 4.0**: sería una violación de licencia. Quien la necesite puede regenerarla desde OSM con el extractor del repositorio. |

---

## 6. Distribución y mantenimiento

**¿Cómo se distribuye?** En el repositorio del proyecto, carpeta `data/publicado/`, con su
`LICENSE`, su `README.md` y un `manifiesto.json` que lista tablas, filas y columnas.

**¿Cómo se regenera?**
```bash
python -m pipeline.ejecutar          # bronce -> plata -> capa oro
python -m pipeline.publicar_dataset  # capa oro -> data/publicado/
```

**¿Quién lo mantiene?** El equipo AbarrotesPOS. Contacto: el repositorio del proyecto.

**¿Se actualizará?** Sí. Cuando la tienda piloto conecte sus ventas reales, entrarán con la
fuente `pos_cliente` y **se publicarán por separado y con otro consentimiento**: no se
mezclarán con las sintéticas sin declararlo explícitamente en una nueva versión de este
datasheet.

**¿Cómo citarlo?**
> Equipo AbarrotesPOS (2026). *Dataset AbarrotesPOS — ventas de tienda de abarrotes*
> (datos sintéticos). TecNM campus Colima. CC BY 4.0.
