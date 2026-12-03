# Visita de validación con una tienda real · 2 de diciembre de 2026

**Cliente:** dueña de una tienda de abarrotes de barrio en Colima, Col. (se omiten nombre y domicilio por privacidad) · **Presentó:** Ángel Salvador Álvarez Fernández · **Duración:** 23 minutos grabados; video editado de unos 12 minutos · **Bono E4:** cliente real (+5)

> En la demostración se usó la **tienda de prueba simulada** (`pos_demo`) y se le dijo así a la clienta al empezar: "los números que va a ver son de una tienda de prueba simulada, inventada por nosotros, porque todavía no hemos tenido un cliente real que nos preste sus ventas".

## 1. Entrevista: cómo es su tienda

Nueve preguntas antes de enseñarle el sistema, para mostrarle primero lo que le sirve.

| Pregunta | Respuesta de la clienta |
|---|---|
| ¿Cuánto tiempo lleva con la tienda? | Cinco años |
| ¿Cómo lleva la venta? | En libreta y de memoria |
| ¿La atiende sola o tiene quien le ayude? | Sola, todo el día, el turno completo |
| ¿Sabe cuánto le queda de ganancia al mes? | Sí |
| ¿Qué producto le deja más ganancia y cuál vende más? | Más ganancia: la cerveza. Más venta: los refrescos |
| ¿Se le acaba la mercancía en días de mucha venta? | Sí, en los productos de abarrotes |
| ¿Fía? | No |
| ¿Qué le da más trabajo o le preocupa? | Acomodar la mercancía y rellenar todos los días el refrigerador |
| ¿Cómo pone sus precios? | El precio sugerido de las listas que le mandan las empresas |

## 2. Qué se le mostró

Resumen, Informe (pronóstico de dos semanas con su banda y el error del 6 % por día), Venta, Productos, días de la semana y eventos, Precios contra PROFECO, Catálogo, Competencia, Clima, clientes con fiado y Pronóstico. Al final se le propuso el **cierre de caja** (`demo/caja_del_dia.py`).

## 3. Qué opinó

> "Me podría servir para tener un mejor control sobre mis ventas y se me hace un sistema muy completo, la verdad no le cambiaría nada."

## 4. Propuesta y resultado

- **Propuesta:** plan Tiendita de [`modelo-negocio.md`](modelo-negocio.md), **$199 al mes**, con el **primer mes gratis** (30 días) y cancelable cuando quiera.
- **Respuesta:** "La verdad sí me interesaría y sí quisiera que me instalaran su sistema en mi tablet."
- **Acuerdo:** firmó la hoja de acuerdo de la prueba de 30 días sin costo. En la siguiente visita se instala en su tableta con un enlace: **https://salvadorafer11.github.io/abarrotespos/** (app instalable en Android, iPhone o iPad que funciona sin internet; guía en [`../../INSTALAR.md`](../../INSTALAR.md)). Ahí registra sus ventas y hace su cierre de caja; sus ventas se quedan en su tableta hasta que las descargue para el análisis.
- **Compromiso de compra:** al terminar la grabación nos confirmó que, si el sistema le sirve en los 30 días, lo contrata. El primer pago se confirma al terminar la prueba.

## 5. Qué cambia en el producto

| Lo que dijo | Qué significa | Qué hacemos |
|---|---|---|
| Lleva la venta en libreta y de memoria | No hay punto de venta del cual leer los tickets | **Hecho:** la app de la tienda tiene la pestaña *Vender* para registrar cada venta en su tableta, sin internet, y la descarga en el formato de la plantilla. La primera semana la capturamos con ella |
| La atiende sola todo el día | Tiene poco tiempo para revisar pantallas | Empezar por Resumen y Pronóstico. Un reporte corto cada lunes vale más que todas las vistas |
| La cerveza le deja más y el refresco se vende más | Confirma la idea de la vista Productos: el que más se vende no es el que más deja | Comprobarlo con sus ventas reales en las primeras dos semanas |
| Se le acaban los abarrotes | El pronóstico de surtido es lo que más le sirve | Avisarle qué surtir antes de las quincenas que caen en fin de semana (Hallazgo 1 del reporte de inteligencia) |
| No fía | La vista de fiado no le aplica | Ocultarla cuando la tienda no tenga fiados (pendiente) |
| Le propusimos el cierre de caja | Cuadrar el efectivo al final del día | **Hecho:** pestaña *Caja* de la app: fondo + ventas en efectivo − retiros contra lo contado, y el historial de cierres |
| Usa el precio sugerido del proveedor | No compara contra el mercado | La vista Precios le dice qué productos están muy arriba de PROFECO (Hallazgo 3) |
| Rellenar el refrigerador le cuesta todos los días | Es trabajo físico que el sistema no quita | Idea a validar: lista diaria de lo que hay que reponer en el refrigerador |

## 6. Evidencia y privacidad

- **Video editado** con los rostros de la clienta y de terceros difuminados y sin datos del domicilio. Queda **fuera del repositorio** y se entrega por Classroom.
- En el repositorio **no** se guardan nombre, domicilio, grabaciones ni la hoja firmada.
- Cuando entren sus ventas, `extractores/ventas_cliente.py` anonimiza a los clientes de fiado y `pipeline/publicar_dataset.py` impide publicar ventas reales (hallazgo H5 de la auditoría).
