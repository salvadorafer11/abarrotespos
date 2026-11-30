# Auditoría cruzada · E3

**Estado:** metodología y plantilla preparadas. Equipo, repositorio y
revisión auditada pendientes de asignación. Sin hallazgos registrados.

El 30 de noviembre de 2026 se revisó `docs/E3/PLAN-CIERRE.md` en
`origin/respaldo-e3` (`059151f`). El plan deja pendiente que el responsable
de Análisis coordine la auditoría. El plan no identifica formalmente un equipo,
un repositorio, una entrega ni su revisión. La auditoría externa queda
pendiente hasta documentar la asignación, el acceso y el SHA a verificar.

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

Agregar una fila por hallazgo verificado. E3 pide al menos seis hallazgos con
evidencia. La tabla se completa tras revisar el repositorio asignado.

| ID | Criterio | Esperado | Observado | Evidencia y reproducción | Severidad | Recomendación y verificación |
|---|---|---|---|---|---|---|

La [plantilla de E2](auditoria-cruzada.md) define **crítico** para un problema
que impide usar el sistema o viola una regla del proyecto, **mayor** para un
incumplimiento de la rúbrica y **menor** para una oportunidad de mejora.
