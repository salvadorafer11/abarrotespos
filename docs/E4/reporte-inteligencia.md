# Reporte de inteligencia · Tu tienda en tres hallazgos

**Para:** el dueño de la tienda · **De:** AbarrotesPOS · **Periodo:** 1-ene-2025 a 15-nov-2026 (684 días) · **Fecha:** diciembre de 2026

> **Importante.** Estas cifras salen de una **tienda de demostración**: ventas simuladas con el comportamiento típico de una tienda de barrio en Colima. Cuando cargues tus ventas reales, el sistema vuelve a calcular todo esto con **tus** números. Lo que aquí se prueba es que el método funciona.

> **Lo que confirmó una tienda real (2-dic).** La dueña de una tienda de abarrotes en Colima nos dijo que se le acaba la mercancía de abarrotes en los días de mucha venta (hallazgos 1 y 2), que pone el precio sugerido del proveedor sin compararlo (hallazgo 3) y que el producto que más vende, el refresco, no es el que más le deja, la cerveza. Aceptó probar el sistema 30 días; con sus ventas este reporte se recalcula ([`visita-cliente.md`](visita-cliente.md)).

---

## Hallazgo 1 · La quincena y el fin de semana juntos te dejan casi 50 % más

| Tipo de día | Ganancia promedio del día |
|---|---|
| Entre semana, día normal | **$1,975** |
| Entre semana, en quincena | $2,362 |
| Fin de semana, día normal | $2,462 |
| **Fin de semana en quincena** | **$2,941 (+49 %)** |

**Qué significa:** cuando la quincena cae en sábado o domingo, no se suman los dos efectos: **se multiplican**. Ese día entra más gente y cada quien compra más. Es el día en que menos te puedes quedar sin mercancía.

**Qué tan seguros estamos:** muy seguros de que el efecto existe. La prueba estadística (MANOVA) da menos de 1 en 100 de que sea casualidad. El tamaño exacto puede cambiar con tus ventas reales.

**Recomendación:** antes de cada quincena que caiga en fin de semana, surte el jueves o viernes **los productos que más te dejan**. La vista Productos del tablero te dice cuáles son.

---

## Hallazgo 2 · Puedes saber cuánto vas a vender las próximas dos semanas

**El pronóstico:** en las dos semanas siguientes se esperan unos **$120,600**. Un día normal entre semana ronda los **$7,900** (entre $6,800 y $9,000), un sábado o domingo los **$10,000**, y la quincena le sube unos **$1,700** al día.

**Qué tan seguros estamos:** lo pusimos a adivinar **4 semanas que no conocía** y se equivocó en promedio **6 % por día**: en un día de $8,000, unos $480 arriba o abajo. Probamos seis formas de pronosticar y nos quedamos con la única cuyos errores ya no tienen patrón, así que el margen que da es confiable.

**Lo que no sabe:** no adivina cosas que no están en el calendario (un cierre de calle, que abra otra tienda enfrente). Y el clima casi no movió la venta, así que no hace falta para pronosticar.

**Recomendación:** usa el pronóstico para **cuánto surtir**, no para cuánto vas a ganar exacto. Revísalo cada lunes en la vista Pronóstico.

---

## Hallazgo 3 · Hay productos donde estás muy arriba del mercado

Comparamos tus precios con **949 precios de PROFECO** de supermercados y tiendas de la zona metropolitana de Guadalajara (octubre de 2026). PROFECO no registra precios en Colima, así que es la zona con datos más cercana.

| Producto | Tu precio | Precio típico en el mercado | Diferencia |
|---|---|---|---|
| Papel higiénico 4 rollos | $36 | $16.68 | **+116 %** |
| Sopa de pasta 200 g | $12 | $7.00 | **+71 %** |
| Azúcar estándar 1 kg | $34 | $22.22 | **+53 %** |
| Refresco de cola 600 ml | $20 | $22.00 | −9 % |
| Pan dulce, pieza | $10 | $11.00 | −9 % |

En total, **14 de 21 productos** están arriba del precio típico, y 7 abajo.

**Qué significa:** en una tienda de barrio es normal cobrar un poco más que el súper, porque el cliente paga por la cercanía. Pero en los tres primeros la diferencia es tan grande que un cliente que compre ahí lo va a notar, y ese producto lo va a ir a comprar al súper (y de paso, todo lo demás).

**Qué tan seguros estamos:** los precios de mercado son reales y oficiales. Lo que puede variar es que sean de Guadalajara y no de Colima, y que tu costo de compra limite cuánto puedes bajar.

**Recomendación:**
1. Revisa **papel higiénico, sopa y azúcar**. Si tu proveedor te los da caros, el sistema te enseña en la vista Precios dónde está la oferta más barata.
2. Los productos donde ya estás **abajo** del mercado (refresco, pan, queso) son tu gancho: anúncialos.

---

## En una línea

**Surte fuerte antes de las quincenas de fin de semana, usa el pronóstico de cada lunes para saber cuánto, y baja o revisa los tres productos donde estás muy arriba del mercado.**

*Siguiente paso:* cargar tus ventas reales (con la plantilla de Excel y el botón "Cargar ventas de la tienda…") para confirmar estos tres hallazgos con tu negocio.

*Detalle técnico de cada número:* `docs/analisis/README.md` (pronóstico y análisis multivariado) y `data/oro/comparativo_precios.csv` (precios de mercado).
