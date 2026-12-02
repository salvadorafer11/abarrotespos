# Retrospectiva PSP de José Rey

**AbarrotesPOS · Calidad · Entrega del 4 de diciembre de 2026**

La bitácora personal contiene **dos sesiones con 23 minutos netos y cinco defectos**, todos registrados el 23 de noviembre de 2026. La revisión encontró los dos defectos de documentación y las pruebas encontraron los dos funcionales. La mejora inmediata es registrar, al momento de corregir, cuánto tomó la corrección y en qué actividad se detectó el defecto. [Bitácora de tiempo][tiempo] · [Bitácora de defectos][defectos]

## Tiempo registrado

Los minutos netos se obtienen restando la hora de inicio y las interrupciones de la hora de fin. El intervalo entre sesiones queda fuera del total.

| Fase registrada | Horario | Interrupciones registradas | Minutos netos | Parte del tiempo registrado |
|---|---|---:|---:|---:|
| Documentación | 14:14–14:20 | 0 min | 6 | 26,1 % |
| Prueba | 14:45–15:02 | 0 min | 17 | 73,9 % |
| **Total** | **2 sesiones** | **0 min** | **23** | **100 %** |

La primera sesión reúne el Plan SQA y los antecedentes normativos. La segunda agrupa ejecución aislada, instrumentos de medición y documentación. Se conserva la fase de cada fila tal como se registró. El CSV registra asistencia de Claude Code en ambas sesiones. [Bitácora de tiempo][tiempo]

## Defectos registrados

| Tipo registrado | IDs | Introducción | Eliminación | Defectos | Parte de la muestra |
|---|---|---|---|---:|---:|
| Documentación | 1, 2 | Documentación | Revisión | 2 | 40 % |
| «Sintaxis» (etiqueta histórica) | 3 | Codificación | «Compilación» (etiqueta histórica) | 1 | 20 % |
| Función | 4, 5 | Codificación | Prueba | 2 | 40 % |
| **Total** | | | | **5** | **100 %** |

La fase de introducción más frecuente fue codificación, con **3 de 5**. Según las etiquetas del CSV, revisión y prueba registran **2 de 5** eliminaciones cada una y «compilación» registra **1 de 5**.

El defecto 3 fue un **incumplimiento de estilo** detectado por análisis estático. Ruff E501 señala que una línea supera la longitud máxima configurada. La fila conserva las etiquetas históricas `sintaxis` y `compilacion` para reproducir el conteo. En futuros registros, clasificar este caso como estilo y registrar la fase en que se corrigió, por ejemplo revisión de código si se corrige allí. [Bitácora de defectos][defectos] · [Regla E501 de Ruff](https://docs.astral.sh/ruff/rules/line-too-long/)

## Qué conviene cambiar en la próxima tarea

| Patrón observado | Acción personal | Cómo comprobarla |
|---|---|---|
| Los defectos 1 y 2 se relacionan con afirmaciones normativas, en particular ediciones, nombres y referencias. | Antes de cerrar un documento, revisar cada afirmación normativa contra una fuente primaria y anotar la edición y el apartado que la respalda. | Cada referencia revisada tiene un enlace y el punto exacto que apoya la afirmación. |
| El defecto 3 llegó hasta la comprobación de Ruff. | Pasar Ruff sobre los archivos tocados al terminar la edición y registrar el resultado en la sesión. | La sesión conserva el resultado de la comprobación y cualquier corrección tiene su entrada de defecto. |
| Los defectos 4 y 5 aparecen en el tratamiento de texto y valores vacíos con pandas. Uno generó una advertencia de regex y el otro exageró el conteo de diferencias. | Probar una muestra pequeña con texto válido, valores vacíos y una diferencia real. Definir qué se espera antes de correrla y revisar las advertencias. | La salida presenta el conteo esperado y permite distinguir un cambio real de un vacío equivalente. |
| Los cinco defectos carecen de minutos de corrección y las sesiones agrupan tareas distintas. | Abrir una fila por fase cuando cambie la actividad. Medir la corrección al realizarla y anotar el defecto de origen si se identifica. | Al cerrar la sesión, cotejar tiempos y defectos con el trabajo registrado en ese momento. |

## Alcance de las conclusiones

Los porcentajes describen esta muestra de un día. Los cinco campos `minutos_correccion` y los cinco campos `defecto_origen` están vacíos. El tiempo de corrección, la densidad de defectos, el error de estimación y el esfuerzo total de E3 quedan sin calcular por falta de tiempos individuales, tamaño, estimación inicial y cobertura de sesiones, respectivamente. El análisis usa los cinco defectos personales y sus fases registradas. [Bitácora de tiempo][tiempo] · [Bitácora de defectos][defectos] · [Referencia PSP del SEI](https://www.sei.cmu.edu/library/the-personal-software-process-psp/)

[tiempo]: ../../calidad/tiempo-jose-rey.csv
[defectos]: ../../calidad/defectos-jose-rey.csv
