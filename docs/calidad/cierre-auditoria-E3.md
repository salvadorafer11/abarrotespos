# Cierre de la auditoría cruzada · hallazgos recibidos

**Auditores:** equipo de Elías Meléndez Guzmán (repositorio `aldosolorsano/laboratorio_datos_precio_aguacate`) · **Recibido:** 1 de diciembre de 2026 · **Revisión auditada:** etiqueta `e3` (`0d9f9d2`) · **Criterios:** ISO/IEC 25010 e ISO/IEC 25012

Cada hallazgo tiene su acción correctiva, su evidencia y la prueba que impide que vuelva. **Estado: 6 de 6 cerrados, 0 abiertos.**

| # | Hallazgo (resumen) | Severidad | Característica ISO | Acción correctiva | Evidencia | Estado |
|---|---|---|---|---|---|---|
| 1 | README claro pero desactualizado: señalaba E2 como entrega actual y no decía la versión de Python | Baja | 25010 · Mantenibilidad (analizabilidad) | README con enlaces a E2, E3 y E4, al índice de Análisis, a la optimización, al dataset y su datasheet; requisito de Python 3.11 o más; comandos de E3 y Análisis | `README.md` (sección inicial y "Cómo correrlo") | Cerrado |
| 2 | Las 4 comparaciones de no regresión se omitían por defecto y el CI no las configuraba | **Alta** | 25010 · Mantenibilidad (capacidad de prueba) | Paso nuevo del CI, "No regresion contra la base 23db671": genera la capa oro de la base y la del commit actual, cada una en su copia (`git worktree`), y corre las 4 comparaciones. El comparador acepta columnas nuevas y rechaza que una existente cambie o desaparezca | `.github/workflows/ci.yml` · `tests/test_no_regresion.py` (`test_comparador_acepta_columnas_nuevas`). Local: 15 de 15 aprobadas, 0 omitidas | Cerrado |
| 3 | `--version` solo etiqueta: los dos comandos de la optimización miden el mismo código | Media | 25010 · Eficiencia de desempeño | Instrucciones con los commits exactos (`23db671` antes, `bcd64a2` después) y una copia por versión; `benchmark.csv` guarda ahora el commit medido y las versiones de pandas y pyarrow | `docs/E3/optimizacion.md` ("Cómo reproducir todo") · `laboratorio/benchmark_pipeline.py` (`_commit`, `_version`) | Cerrado |
| 4 | Al unir el clima a `ventas_diarias` se perdía su linaje; el que quedaba era el de las ventas | **Alta** | 25012 · Trazabilidad | Se conservan `clima_fuente`, `clima_archivo_bronce` y `clima_capturado_utc` aparte del linaje de ventas. También llegan al dataset publicado | `pipeline/ejecutar.py` (función `oro`) · `tests/test_cierre_auditoria.py::test_h4_*` · `data/publicado/ventas_diarias.csv` | Cerrado |
| 5 | El publicador aceptaba `fuente = pos_cliente` y seguía declarando datos sintéticos | **Alta** | 25012 · Exactitud y credibilidad | La publicación se bloquea si alguna fila trae una fuente distinta de `pos_demo`. Las ventas reales nunca salen con la declaración CC BY 4.0 de datos sintéticos | `pipeline/publicar_dataset.py` (`validar`, `FUENTES_PERMITIDAS`) · `test_h5_no_publica_ventas_reales` | Cerrado |
| 6 | Si faltaba una tabla, publicaba igual y dejaba el CSV viejo aunque ya no estuviera en el manifiesto | Media | 25012 · Completitud y consistencia | Exige las 5 tablas antes de escribir. Arma el paquete en una carpeta temporal y solo entonces reemplaza la publicada | `pipeline/publicar_dataset.py` (`main`) · `test_h6_tabla_faltante_*` · `test_h6_publicacion_completa_*` | Cerrado |

**Severidad.** Alta: puede llevar a publicar o creer un dato falso. Media: impide reproducir o deja inconsistencias. Baja: documentación.

## Verificación

```bash
python -m pytest -q                                  # 66 aprobadas (4 de no regresión se activan en CI)
python -m pytest -q tests/test_cierre_auditoria.py   # las 4 pruebas de este cierre
ruff check .
```

## Lo que aprendimos de la auditoría

Los dos hallazgos más serios (4 y 5) son de **credibilidad del dato**, no de código que truena. Las pruebas pasaban, pero no comprobaban lo que el dataset promete. La auditoría externa vio lo que el equipo ya no veía por estar dentro.

---

## Nuestra auditoría al equipo de Elías

Ver [`auditoria-cruzada-E3.md`](auditoria-cruzada-E3.md).
