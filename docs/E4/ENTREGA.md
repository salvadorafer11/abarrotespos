# Entrega E4 · AbarrotesPOS (Trusted Data Lab)

**Equipo:** Ángel Salvador Álvarez Fernández (Análisis) · Julio Alberto Orozco Téllez (Ingeniería de Datos) · José Rey Sánchez Navarro (Calidad) · **Etiqueta:** `e4` · **App pública:** https://salvadorafer11.github.io/abarrotespos/ · **Tablero completo:** instalador de Windows o `streamlit run tablero/app.py` · **Video de portafolio:** [`video/portafolio.mp4`](video/portafolio.mp4)

## Resumen en tres líneas

AbarrotesPOS le dice a una tienda de barrio cuánto va a vender las próximas dos semanas (6 % de error), qué días se le dispara la venta y dónde está caro contra el mercado. Los datos entran a bronce con su huella SHA-256, pasan una puerta de calidad con cuarentena y llegan al tablero con linaje. Cada cambio corre más de 70 pruebas y una no regresión en CI; una auditoría externa nos encontró 6 hallazgos y los 6 están cerrados.

## Rúbrica E4 (una calificación para las tres materias)

| Criterio (puntos) | Evidencia | Estado |
|---|---|---|
| Pitch (20) | [`pitch-demo-day.md`](pitch-demo-day.md): guion de 7 min por las tres preguntas del cliente | Listo para el 2-dic |
| Demo en vivo (20) | `python -m demo.caja_del_dia`: llegan 203 tickets → bronce con SHA-256 → puerta de calidad (3 a cuarentena con motivo) → oro → tablero. Plan B: [`video/portafolio.mp4`](video/portafolio.mp4), que recorre el mismo flujo | Listo, con el plan B grabado |
| App para la tienda | [App instalable](https://salvadorafer11.github.io/abarrotespos/) en Android, iPhone o iPad, sin internet: resumen, pronóstico, precios contra PROFECO, registro de ventas y cierre de caja ([`pwa/`](../../pwa/)). Es la que se instala a la clienta | Lista |
| Reporte de inteligencia (20) | [`reporte-inteligencia.md`](reporte-inteligencia.md): 3 hallazgos para el dueño (quincena × fin de semana, pronóstico, precios contra PROFECO), con evidencia, incertidumbre, recomendaciones y lo que confirmó la tienda real | Listo |
| Reporte técnico y relatoría final (20) | [`../reporte-final.pdf`](../reporte-final.pdf) (Julio, 2-dic) y [`../relatoria-final.md`](../relatoria-final.md): cronología con las horas de los tres, decisiones, defectos, uso de IA declarado y la reflexión de cada integrante | Completos: los tres entregaron su reflexión y sus horas |
| Preguntas cruzadas (10) | Banco de preguntas por materia en [`pitch-demo-day.md`](pitch-demo-day.md#preguntas-cruzadas-cada-quien-debe-poder-contestar-estas) | Repasar antes del pitch |
| Modelo de negocio (10) | [`modelo-negocio.md`](modelo-negocio.md): cliente, precio, costo de operar y margen; precio presentado a una tienda real | Listo |
| Bono cliente real (+5) | [`visita-cliente.md`](visita-cliente.md): visita del 2-dic a una tienda de abarrotes en Colima. Entrevista de 9 preguntas, demo, opinión de la clienta y propuesta de $199 al mes: aceptó la prueba de 30 días sin costo y firmó la hoja de acuerdo. Video editado con rostros difuminados (fuera del repositorio, se entrega por Classroom) | Hecho |
| Bono Sello TDL (+5) | [`../calidad/sello-tdl.md`](../calidad/sello-tdl.md): los 6 criterios medidos con evidencia. Cumple 4 de 6 (completitud 99.4 %, 0 secretos, 0 hallazgos críticos, reproducible en máquina limpia); faltan disponibilidad de 14 días (90 %) y cobertura (56 % contra 60 %) | No se solicita: no cumple todos |

## Evidencia por materia (lo que E4 integra)

- **Ingeniería de Datos:** pipeline bronce → plata → oro con linaje (también del clima), PROFECO, optimización medida ([`docs/E3/optimizacion.md`](../E3/optimizacion.md)), dataset CC BY 4.0 con datasheet, contrato de la capa oro ([`docs/E3/contrato-oro.md`](../E3/contrato-oro.md)).
- **Análisis Estadístico:** [`docs/analisis/README.md`](../analisis/README.md): pronóstico (E1), experimento factorial (E2), mapa multivariado (E3).
- **Calidad:** CI con no regresión, [`docs/calidad/cierre-auditoria-E3.md`](../calidad/cierre-auditoria-E3.md) (6 de 6 cerrados), [`docs/calidad/auditoria-cruzada-E3.md`](../calidad/auditoria-cruzada-E3.md) (auditoría al Observatorio del Aguacate), ISO 25010 y 25012.

## Pendientes para el viernes 4 (etiqueta `e4` antes de las 17:59)

> **Todo el contenido está entregado.** Solo falta crear la etiqueta `e4`, que congela el repositorio tal como esté en ese momento.

| Entregable | Responsable |
|---|---|
| ~~Reporte de inteligencia de 2 páginas~~ (hecho) | Ángel |
| ~~`docs/reporte-final.pdf`~~ (hecho el 2-dic) | Julio |
| ~~Relatoría final: reflexión y horas de Julio~~ (hecho el 4-dic) | Julio |
| ~~Relatoría final: reflexión de Calidad y horas~~ (hecho el 4-dic) | José Rey |
| ~~Video para el portafolio~~ (hecho el 4-dic: [`video/portafolio.mp4`](video/portafolio.mp4), 2 min 40 s) | Julio |
| ~~MoProSoft/CMMI y retrospectiva PSP~~ (hechos: [`autoevaluacion-moprosoft-cmmi.md`](../calidad/autoevaluacion-moprosoft-cmmi.md), [`retrospectiva-psp-jose-rey.md`](../calidad/retrospectiva-psp-jose-rey.md)) | José Rey |
| ~~Evidencia de la visita~~ (hecha el 2-dic: [`visita-cliente.md`](visita-cliente.md) y video editado) | Ángel |
| ~~App para instalar en la tienda~~ (en línea el 3-dic) | Ángel |
| Etiqueta `e4` (Releases → Draft a new release → tag `e4`) | Ángel, al final |
