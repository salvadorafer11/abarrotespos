# Auditoría cruzada · E3

**Equipo auditado:** Observatorio del Aguacate (Elías Meléndez Guzmán y equipo) · **Repositorio:** [`aldosolorsano/laboratorio_datos_precio_aguacate`](https://github.com/aldosolorsano/laboratorio_datos_precio_aguacate) · **Revisión:** etiqueta `e4` (`b4acffa`), con `e3` (`a7e69bc`) como referencia · **Fecha:** 1 de diciembre de 2026 · **Auditores:** equipo AbarrotesPOS · **Criterios:** rúbricas E3/E4, ISO/IEC 25010 e ISO/IEC 25012

**Estado:** 7 hallazgos verificados (1 crítico, 3 mayores, 3 menores) y 6 controles satisfactorios.

**Cómo se revisó.** Lectura del código, los flujos de CI, el datasheet y el dataset publicado; historial de GitHub Actions (página pública); `ruff` como análisis estático. **No se ejecutó código del repositorio auditado** (política de seguridad: no correr código descargado sin revisión). Por eso, la reproducción dinámica (instalar y correr las pruebas) queda indicada en cada hallazgo para que el equipo auditado la confirme.

## Alcance y procedimiento

1. Registrar equipo, repositorio, SHA completo o etiqueta, fecha, entorno y
   permisos disponibles. Usar la rúbrica E3 y los criterios de calidad
   aplicables de ISO/IEC 25010 e ISO/IEC 25012.
2. Inspeccionar el README, el contrato, el CI, la comparativa de optimización
   y el paquete publicado en la misma revisión. Reproducir las verificaciones
   autorizadas en una copia aislada.
3. Para cada observación, conservar el criterio, el paso reproducible, el
   resultado esperado y el observado, y la ruta, línea o salida que lo
   respalda. Registrar los controles satisfactorios y los bloqueados por
   separado. Una verificación bloqueada se convierte en hallazgo solo si la
   ausencia de evidencia incumple un criterio verificable.
4. Clasificar y proponer una corrección concreta con su forma de verificación.
   Cerrar con el total por severidad, las acciones prioritarias y el enlace a
   la auditoría recibida cuando esté disponible.

## Verificaciones y evidencias previstas

| Verificación | Evidencia que se debe conservar |
|---|---|
| Reproducibilidad y CI | Comandos del README, versiones, códigos de salida y ejecución de CI vinculada al SHA. |
| Contrato y agregaciones | Contrato, esquema de las salidas y comparación con plata de claves, nulos y valores por grupo. |
| No regresión | SHA base confirmado, hashes de entradas y diferencias por clave frente a la salida posterior. |
| Optimización y errores | Réplicas crudas, entorno, tiempo y memoria. Evidencia separada de casos Pandera, cuarentena y diagnósticos Ruff. |
| Publicación y documentación | Comprobación de descarga y lectura, inventario, licencia y datasheet acordes al contenido. |
| Linaje y confidencialidad | Muestra rastreable hasta la fuente y revisión de campos sensibles del artefacto publicado. |

## Registro de hallazgos

| ID | Criterio | Esperado | Observado | Evidencia y reproducción | Severidad | Recomendación y verificación |
|---|---|---|---|---|---|---|
| A1 | ISO 25010 · Mantenibilidad (capacidad de prueba); rúbrica E1 · Integración continua | El CI corre ruff, pruebas y pipeline en cada push, en verde | El flujo **"Validación E1 y E2" falló en las 14 corridas desde E3** (#19 a #32), incluidos los commits de las etiquetas `e3` (`a7e69bc`) y `e4` (`b4acffa`). Falla en ruff (6 errores F401, imports sin usar) y, como es el primer paso, **las pruebas, el pipeline y pip-audit nunca corren** | Actions → Validación E1 y E2 → corrida #32 → paso `ruff check`: "Found 6 errors", p. ej. `src/transformadores/integrar_redes.py:8` (`datetime.timezone` sin usar). La última corrida en verde es la #18 (`d745697`) | **Crítico** | `ruff check --fix` y commit. Proteger `main` exigiendo el CI en verde. Verificar: corrida verde vinculada al SHA de la etiqueta |
| A2 | ISO 25010 · Mantenibilidad (capacidad de prueba) | El CI instala lo que usan las pruebas y corre el pipeline de la etapa | `validacion-e1.yml` instala `requirements-e2.txt` (pandas, pandera, statsmodels, requests): **sin pyarrow, scikit-learn ni plotly**. Pero `tests/test_e3.py:23` usa `pd.read_parquet` y `laboratorio/multivariado.py:29` importa `sklearn`. Tampoco corre `pipeline.e3` ni `laboratorio.multivariado`. Aun corrigiendo A1, la parte de E3 seguiría sin verificarse | `.github/workflows/validacion-e1.yml` (paso `pip install -r requirements-e2.txt`) · `requirements-e3.txt` · reproducir: venv solo con `requirements-e2.txt` y `python -m unittest tests.test_e3` | **Mayor** | Instalar `requirements-e3.txt` en CI; agregar `python -m pipeline.e3` y `python -m laboratorio.multivariado`. Verificar: corrida verde con esos pasos |
| A3 | ISO 25010 · Fiabilidad (tolerancia a fallos, madurez); ISO 25012 · Actualidad | Si una fuente no se pudo capturar, queda registrado y el tablero lo dice | En la actualización semanal, `openmeteo.py`, `banxico.py` y `sniim.py` terminan en `\|\| echo "Aviso…"`: si fallan, **el job sale en verde** y el tablero de GitHub Pages se republica con datos viejos sin avisar al usuario | `.github/workflows/actualizacion-automatica.yml` líneas 42, 47 y 50 | **Mayor** | Registrar cada fallo en una bitácora (insumo de MTBF/MTTR); mostrar "datos al <fecha>" en el tablero; hacer fallar el job si falla SNIIM, la fuente principal. Verificar: simular un fallo de red y revisar bitácora y tablero |
| A4 | ISO 25012 · Completitud; rúbrica E3 · Dataset publicado (ficha técnica completa) | El datasheet declara la cobertura real de cada columna | En `data/curado/precios_aguacate_mexico.csv` (15,338 filas): clima vacío en **33.0 %** (5,059), redes sociales en **78.4 %** (12,026) y Reddit en **98.9 %** (15,170). `posts_mencionando_aguacate` vale 1 en todas las filas con dato. La sección "2. Composición" del datasheet describe las columnas, pero **no reporta estos vacíos** | Conteo con `pandas.read_csv(...).isna().sum()` sobre el CSV publicado · `docs/E3/datasheet.md` línea 39 en adelante | **Mayor** | Agregar al datasheet una tabla de cobertura por columna y el motivo del vacío (p. ej., clima solo por origen conocido). Valorar no publicar las columnas de Reddit, casi vacías. Verificar: tabla en el datasheet que cuadra con el conteo |
| A5 | Rúbrica E4 · Reporte técnico (entregable de Classroom) | `docs/reporte-final.pdf`, como pide la tarea E4 de Classroom | Existe `docs/E4/reporte-tecnico-final.md`, pero **no hay ningún PDF** en `docs/` ni en `docs/E4/` | Listado de `docs/` y `docs/E4/` en la etiqueta `e4` | Menor | Exportar el reporte a `docs/reporte-final.pdf` antes de la etiqueta final. Verificar: el archivo existe y abre |
| A6 | ISO 25010 · Mantenibilidad (analizabilidad) | El README refleja el estado actual y cómo instalar | "Estado del Proyecto" (`README.md` líneas 6 a 10) llega hasta E3 aunque ya existen la etiqueta `e4` y `docs/E4/`. `requirements.txt` solo trae `requests`, y el uso rápido pide `requirements-e3.txt`: quien instale `requirements.txt` no puede correr nada | `README.md` · `requirements.txt` | Menor | Agregar E4 al estado, con enlaces a pitch, reporte e inteligencia; que `requirements.txt` incluya todo (o apunte a `requirements-e3.txt`). Verificar: instalación limpia con `pip install -r requirements.txt` y el uso rápido corre |
| A7 | ISO 25010 · Portabilidad (instalabilidad) | Versiones fijas para reproducir los números publicados | E1 fija versiones exactas (`pandas==2.3.3`, `statsmodels==0.14.6`), pero E3 usa rangos abiertos (`pyarrow>=15`, `scikit-learn>=1.4`, `plotly>=5.20`). Una instalación futura puede dar otros resultados en PCA o Parquet | `requirements-e1.txt` contra `requirements-e3.txt` | Menor | Fijar versiones en `requirements-e3.txt` (`pip freeze` de la máquina del benchmark). Verificar: el benchmark registra versiones que coinciden |

## Controles satisfactorios

| Control | Evidencia |
|---|---|
| Sin secretos en el código | Búsqueda de tokens o llaves en `.py`, `.yml` y `.bat`: ninguno. Banxico, INEGI y Reddit se leen de `secrets.*` y variables de entorno (`src/extractores/inegi.py:14`) |
| Seguridad en CI | `pip-audit` y `gitleaks` configurados en `validacion-e1.yml` (aunque hoy no llegan a correr por A1) |
| Linaje por fuente | El dataset publicado trae `archivo_sniim`, `archivo_banxico`, `archivo_clima`, `archivo_redes` y `archivo_reddit` por separado: cada valor se rastrea a su archivo de bronce |
| Sin duplicados | 0 filas duplicadas completas en las 15,338 del dataset publicado |
| Dataset dual | CSV y Parquet publicados bajo CC BY 4.0, con prueba de paridad (`tests/test_e3.py::test_paridad_csv_y_parquet`) |
| Sin datos personales | El dataset trae conteos agregados de redes, sin usuarios ni textos |

## Resumen y acciones prioritarias

| Severidad | Total |
|---|---|
| Crítico | 1 (A1) |
| Mayor | 3 (A2, A3, A4) |
| Menor | 3 (A5, A6, A7) |

**Prioridad para antes del Demo Day:** A1. Es un comando (`ruff check --fix`) y deja el CI en verde, que es la evidencia de "por qué se puede confiar en el sistema". Después siguen A2 y A4.

Auditoría que recibimos de este mismo equipo y su cierre: [`cierre-auditoria-E3.md`](cierre-auditoria-E3.md).

La escala de severidad es la de la [plantilla de E2](auditoria-cruzada.md): **crítico** para un problema que impide usar el sistema o viola una regla del proyecto, **mayor** para un incumplimiento de la rúbrica y **menor** para una oportunidad de mejora.
