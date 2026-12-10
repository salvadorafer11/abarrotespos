# Dataset AbarrotesPOS — ventas de tienda de abarrotes

**Licencia:** CC BY 4.0 (ver `LICENSE`) · **Generado:** 2026-12-10
**Ficha técnica completa (datasheet):** `docs/E3/datasheet.md` del repositorio.

## ⚠️ Lo primero que debes saber

Las ventas de este dataset son **sintéticas**, generadas con un simulador propio
(`pipeline/ventas_demo.py`, semilla 42) que reproduce patrones reales de una tienda de
abarrotes mexicana: más venta en quincena, más en fin de semana, picos en eventos locales
y un porcentaje de ventas fiadas. **No son transacciones de un negocio real.** Sirven para
aprender, hacer pruebas y comparar métodos; **no** para estimar el mercado real ni para
tomar decisiones de negocio.

## Archivos

| Archivo | Filas | Contenido |
|---|---:|---|
| `ventas_diarias.csv` | 684 | Una fila por día y evento: tickets, piezas, venta, ganancia, venta fiada, día de la semana y el clima de ese día. |
| `ventas_producto_mes.csv` | 575 | Una fila por mes y producto: piezas, venta y ganancia. |
| `margen_por_producto.csv` | 25 | Una fila por producto: piezas, tickets, venta, ganancia y margen porcentual, ordenado por ganancia. |
| `ventas_por_evento.csv` | 4 | Una fila por evento (quincena, cabalgata, normal): días, venta total, venta promedio por día y ganancia. |
| `ventas_por_dia_semana.csv` | 7 | Una fila por día de la semana: venta y ganancia promedio. |

Cada tabla conserva sus columnas de **linaje** (`fuente`, `archivo_bronce`, `capturado_utc`):
con ellas cualquier cifra se rastrea hasta el archivo crudo del que salió y su SHA-256.

## Qué NO se incluye y por qué

- `fiados_por_cliente`: información de deuda por cliente; minimización de datos
- `competencia_tienda_piloto`: derivada de OpenStreetMap (ODbL), incompatible con CC BY 4.0

## Cómo se reproduce

```bash
python -m pipeline.ejecutar          # bronce -> plata -> capa oro
python -m pipeline.publicar_dataset  # capa oro -> data/publicado/
```

## Cómo citarlo

> Equipo AbarrotesPOS (2026). *Dataset AbarrotesPOS — ventas de tienda de abarrotes*
> (datos sintéticos). TecNM campus Colima. CC BY 4.0.
