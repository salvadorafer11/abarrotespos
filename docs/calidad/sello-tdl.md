# Sello TDL · evaluación con evidencia

**AbarrotesPOS · medido el 3 de diciembre de 2026 sobre `main`**

El PDF del proyecto otorga el Sello TDL solo si se cumplen **todos** los criterios con evidencia. Esta es la medición honesta:

| Criterio | Umbral | Medido | Evidencia | ¿Cumple? |
|---|---|---|---|---|
| Disponibilidad medida de la captura | 95 % en los últimos 14 días | La captura diaria corre desde el 24-nov. Corridas: **9 de 9 exitosas**. Por día calendario: **9 de 10 días** (24-nov a 3-dic, el 1-dic no hubo corrida porque GitHub retrasa los horarios programados). Solo existen 10 de los 14 días que pide la ventana | `.github/workflows/captura.yml` y su historial en *Actions → captura*. Commits `captura-automatica` en `data/` | **No** (90 % y ventana incompleta) |
| Completitud de la capa oro (ISO/IEC 25012) | 95 % | **99.4 %** de celdas no nulas en las 9 tablas de `data/oro/`, sin contar las columnas opcionales `evento` y `mejor_cadena`. Los únicos nulos son los 4 productos sin equivalente en PROFECO en `comparativo_precios.csv` | `data/oro/*.csv` y [`iso25012-dataset.md`](iso25012-dataset.md) | **Sí** |
| Cobertura de pruebas automáticas | 60 % | **56 %** de líneas (`pytest --cov` sobre `pipeline`, `extractores`, `laboratorio`, `tablero` y `pwa`; 85 pruebas). Lo que baja el promedio son los scripts de laboratorio (`pronostico.py`, `multivariado.py`, `benchmark_pipeline.py`) que se corren a mano | `tests/` | **No** (le faltan 4 puntos) |
| Secretos expuestos en el repositorio | 0 | **0**. gitleaks 8.24.3 revisa todo el historial en cada push | Trabajo `seguridad` de `.github/workflows/ci.yml`, en verde en `main` | **Sí** |
| Hallazgos críticos de auditoría abiertos | 0 | **0**. Los 6 hallazgos de la auditoría recibida están cerrados con su prueba | [`cierre-auditoria-E3.md`](cierre-auditoria-E3.md) y `tests/test_cierre_auditoria.py` | **Sí** |
| Reproducibilidad | Un tercero clona el repositorio y obtiene los mismos resultados | En cada push, CI clona en una máquina limpia, instala desde cero, corre el pipeline y compara contra los valores esperados (no regresión 15/15). El instalador se arma y se prueba en una Windows limpia | `ci.yml`, `instalador.yml`, `tests/test_no_regresion.py` y [`../../INSTALAR.md`](../../INSTALAR.md) | **Sí**, por máquina limpia. Falta la constancia de una persona externa |

## Resultado

**Cumple 4 de 6. No se solicita el sello en E4.** Lo decimos tal cual: el bono pide los seis.

## Qué falta para obtenerlo

1. **Disponibilidad:** dejar correr la captura sin fallas hasta tener 14 días seguidos. Desde el 24-nov eso es a partir del 7 de diciembre, después de la entrega. Ayuda agregar una segunda hora programada en `captura.yml` para que un retraso de GitHub no deje un día sin captura.
2. **Cobertura:** agregar pruebas rápidas de `laboratorio/multivariado.py` y `laboratorio/pronostico.py` con los datos de oro. Con eso pasa del 60 %.
3. **Reproducibilidad:** pedirle a otro equipo que clone, corra `iniciar.bat` o `iniciar.sh` y compare los números del tablero. Su constancia se agrega aquí.
