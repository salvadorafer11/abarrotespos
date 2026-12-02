# Autoevaluación MoProSoft/CMMI de AbarrotesPOS

**José Rey · Calidad · E3/E4 · Entrega del 4 de diciembre de 2026**

El proyecto muestra prácticas de planificación, verificación y corrección respaldadas por documentos, mediciones y una corrida de CI. La brecha principal es vincular esa evidencia con el SHA de entrega y conservar el seguimiento en cada hito. Esta autoevaluación académica abarca prácticas seleccionadas del proyecto. La capacidad y madurez de la organización quedan sin evaluar.

MoProSoft, referenciado en la NMX-I-059-2-NYCE-2016, organiza el trabajo en procesos de Alta Dirección, Gestión y Operación. Aquí se revisan actividades de Gestión y Operación que tienen evidencia en E3/E4. CMMI agrupa prácticas de mejora y desempeño en áreas de práctica. La segunda matriz usa esas áreas como referencia temática. Cada matriz tiene su propio alcance. [Declaratoria de MoProSoft](https://dof.gob.mx/normasOficiales/6138/seeco15_C/seeco15_C.html) · [Método de evaluación CMMI](https://prod.cmmiinstitute.com/learning/appraisals/method)

**Criterio de cumplimiento del ejercicio.** *Evidenciado* significa que hay un artefacto o resultado que demuestra la actividad acotada de la fila. *Parcial* significa que hay evidencia de una parte, con un aspecto por comprobar. *Sin evidencia* indica que las fuentes revisadas no permiten constatar la actividad. Estas categorías son cualitativas.

## MoProSoft

| Proceso y práctica observada | Evidencia | Cumplimiento | Brecha | Acción y criterio de cierre |
|---|---|---|---|---|
| Gestión de Procesos · definir el proceso de Calidad | El [Plan SQA](../plan-sqa.md) §§3, 5–8 define responsables, objetivos, revisiones, pruebas y tratamiento de defectos. | Evidenciado | Parte de las cifras y criterios del plan corresponde a E2. | Actualizar la referencia de cada criterio E3/E4 con su artefacto, revisión y resultado. |
| Administración de Proyectos Específicos · planificar y seguir el cierre | El [plan de cierre][plan] asigna responsables, hitos y alternativas ante bloqueos. La [ficha E4][entrega] identifica entregables pendientes. | Parcial | Los documentos son cortes de fechas distintas. Falta un estado consolidado por entregable en el SHA final. | Cerrar cada punto con fecha, responsable y enlace al artefacto o a la decisión pendiente. |
| Desarrollo y Mantenimiento de Software · verificar salidas de oro | [Pruebas de oro][oro], [comparador][comparador] y [paso de CI][paso] exitoso. Se comparan cuatro salidas comunes con la base `23db671`. | Evidenciado | La corrida verificada corresponde al PR de cierre. La comparación histórica de competencia tuvo cero filas en la medición documentada; el comportamiento con datos tiene una prueba sintética aparte. | Vincular la corrida del SHA de entrega y conservar el caso sintético con filas como evidencia complementaria. |
| Desarrollo y Mantenimiento de Software · validar con el usuario | El Plan SQA §7 define aceptación con el dueño y el plan de cierre agenda visita y demostración. | Sin evidencia de ejecución | Falta evidencia de tareas realizadas por la persona usuaria y su resultado. | Registrar tareas, resultado y observaciones de aceptación en la ficha de visita, sin datos personales. |

## CMMI

| Área de práctica y actividad observada | Evidencia | Cumplimiento | Brecha | Acción y criterio de cierre |
|---|---|---|---|---|
| Planificación y seguimiento · organizar tareas y revisar desviaciones | El [plan de cierre][plan] identifica bloqueos, etapas y alternativas, y la [ficha E4][entrega] asigna los pendientes de Calidad. | Parcial | Falta seguimiento consolidado de cambios respecto al plan y su justificación. | Registrar fecha prevista, fecha efectiva, motivo de desviación y decisión en cada hito. |
| Gestión de configuración · identificar la versión evaluada | Git identifica la etiqueta propia `e3` como `0d9f9d2`, el cierre como `17f9616` y el candidato del [PR verificado][corrida] con ese último SHA de origen. | Parcial | Falta vincular etiqueta final, código, paquete y corrida de la misma revisión de entrega. | Publicar las cuatro referencias en la ficha de entrega y comprobar que correspondan a la misma revisión. |
| Aseguramiento de calidad de procesos · revisar y dar seguimiento a hallazgos | [Cierre recibido][cierre] con seis hallazgos marcados como cerrados y evidencias asociadas. [Auditoría emitida][auditoria] con siete hallazgos y seis controles satisfactorios. | Evidenciado | La auditoría emitida documenta lectura, análisis estático e historial de CI. La confirmación dinámica queda pendiente. | Conservar respuesta y evidencia de corrección del equipo auditado si se requiere confirmar sus hallazgos. |
| Verificación y validación · comprobar contratos y regresiones | El [job de pruebas][job] pasó Ruff, pytest, pipeline y no regresión. El [comparador][comparador] admite columnas nuevas y comprueba claves, tipos, nulos y valores de columnas existentes, con tolerancia absoluta de `1e-8` para flotantes. | Parcial | Hay verificación automatizada. La aceptación con el dueño sigue pendiente de evidencia. | Adjuntar a la entrega la corrida y el resultado de las tareas de aceptación registradas en la visita. |
| Gestión del desempeño y medición · comparar resultados con entradas controladas | Las [métricas E3](metricas-E3.md) registran 137 867 filas aceptadas antes y después, cero casos de Pandera, cero filas en cuarentena y cero diagnósticos Ruff en ambas mediciones. Se conservaron SHA, hashes y entorno. La [medición ISO/IEC 25012][dataset] documenta 1 295/1 295 filas reconciliadas y 5/5 CSV leídos para el paquete de `bcd64a2`. | Evidenciado | Los ceros describen la entrada sintética usada. La medición del paquete corresponde a una revisión anterior al cierre. | Medir el paquete final y conservar por separado una prueba con entradas inválidas y resultado esperado. |

## Evidencia para la defensa

La [corrida del PR][corrida] reporta éxito para `17f9616d4412460fc100176dfab74a8d141e1852`. En el [paso dedicado][paso] se verifica el resultado verde de la comparación contra la base. El [informe de cierre][cierre] respalda **15 pruebas aprobadas y cero omisiones en local**. La API devolvió HTTP 403 al consultar el log detallado, así que el conteo de esa corrida queda por corroborar en GitHub. Conviene confirmar también la cifra «más de 70» del [guion][pitch] antes de decirla. La suite general y el paso dedicado se solapan.

Para responder por qué confiar en el sistema, explicar qué compara el CI y mostrar un cambio derivado de la auditoría. El caso H5 muestra que el publicador comprueba el origen de las filas de ventas y bloquea una publicación si encuentra un origen distinto de `pos_demo`. El informe documenta el control y su prueba. [Paso de no regresión][paso] · [Cierre de auditoría][cierre]

[plan]: https://github.com/salvadorafer11/abarrotespos/blob/059151f/docs/E3/PLAN-CIERRE.md
[entrega]: https://github.com/salvadorafer11/abarrotespos/blob/c94da8e70a4b3f165ba0476605c02b8406ee5f1f/docs/E4/ENTREGA.md
[oro]: https://github.com/salvadorafer11/abarrotespos/blob/17f9616d4412460fc100176dfab74a8d141e1852/tests/test_oro.py
[comparador]: https://github.com/salvadorafer11/abarrotespos/blob/17f9616d4412460fc100176dfab74a8d141e1852/tests/test_no_regresion.py
[corrida]: https://github.com/salvadorafer11/abarrotespos/actions/runs/46806429851
[job]: https://github.com/salvadorafer11/abarrotespos/actions/runs/46806429851/job/143205515010
[paso]: https://github.com/salvadorafer11/abarrotespos/actions/runs/46806429851/job/143205515010#step:8:1
[cierre]: https://github.com/salvadorafer11/abarrotespos/blob/17f9616d4412460fc100176dfab74a8d141e1852/docs/calidad/cierre-auditoria-E3.md
[auditoria]: https://github.com/salvadorafer11/abarrotespos/blob/17f9616d4412460fc100176dfab74a8d141e1852/docs/calidad/auditoria-cruzada-E3.md
[dataset]: https://github.com/salvadorafer11/abarrotespos/blob/17f9616d4412460fc100176dfab74a8d141e1852/docs/calidad/iso25012-dataset.md
[pitch]: https://github.com/salvadorafer11/abarrotespos/blob/c94da8e70a4b3f165ba0476605c02b8406ee5f1f/docs/E4/pitch-demo-day.md
