# Modelo de negocio · AbarrotesPOS

**Quién paga:** el dueño de una tienda de abarrotes de barrio (giro SCIAN 461110), que ya vende pero no sabe cuánto gana, qué producto le deja más ni cuánto surtir.

**Por qué paga:** porque deja de surtir a ciegas. Sabe cuánto va a vender las próximas dos semanas (error del 6 % en la prueba), qué días se le dispara la venta (quincena y fin de semana) y dónde está más caro que el mercado (PROFECO).

**Modelo:** renta mensual (reporte por suscripción, uno de los modelos de la guía del proyecto).

> Las cifras de esta página son **supuestos de trabajo**, marcados así. Se validan con el cliente piloto el jueves 3 de diciembre: ¿cuánto pagaría?, ¿qué le sirve más?, ¿cuánto tiempo de soporte necesita?

## Precio

| Plan | Precio al mes | Incluye |
|---|---|---|
| **Piloto** | $0 el primer mes | Tablero completo con sus ventas; a cambio, permiso para usar sus datos agregados y una carta de opinión |
| **Tiendita** | **$199** | Tablero, pronóstico de 2 semanas, comparación de precios, alertas de fiado, soporte por WhatsApp |
| **Tiendita +** | $349 | Lo anterior más un reporte semanal por WhatsApp ("esta semana surte más refresco; el arroz te está quedando caro") y ajuste de eventos locales |

**Referencia del profe Mónico (18-nov):** "con que lo vendan a 50 pesos ya me doy por bien servido; a 10 personas son 500". El precio de $199 es un **supuesto**. Se puso así porque es menos que lo que una tienda pierde por un fin de semana de quincena mal surtido. Según el modelo, la quincena sube unos $1,700 la venta de un día.

## Costo de operar (por tienda, al mes)

| Concepto | Costo | Nota |
|---|---|---|
| Nube (GitHub Actions, alojamiento del tablero) | $0 | Los planes gratuitos alcanzan para decenas de tiendas con capturas diarias. Se paga cuando se escale |
| Datos externos (PROFECO, Open-Meteo, OpenStreetMap) | $0 | Fuentes abiertas |
| Soporte e instalación | **$100** | Supuesto: 1 hora al mes por tienda a $100/hora |
| Datos móviles y WhatsApp | $10 | Supuesto: parte del plan de celular |
| **Total** | **≈ $110** | |

## Números

| Tiendas | Ingreso mensual (plan Tiendita) | Costo mensual | Margen mensual |
|---|---|---|---|
| 1 | $199 | $110 | $89 |
| 10 | $1,990 | $1,100 | $890 |
| 20 | $3,980 | $2,200 | **$1,780** |
| 50 | $9,950 | $5,500 | $4,450 |

**Punto de equilibrio:** desde la primera tienda, porque no hay costo fijo mientras la nube sea gratuita. El margen crece cuando el soporte baja de 1 hora por tienda (tiendas que ya saben usarlo) o cuando entran clientes del plan Tiendita +.

## Riesgos y cómo se atienden

| Riesgo | Respuesta |
|---|---|
| El dueño no captura sus ventas | El sistema lee el corte del punto de venta que ya tenga, o la tableta del piloto. Sin ventas reales no hay producto: es lo primero que se valida |
| No quiere compartir sus datos | Sus datos no salen de su tablero. Solo se publica la demo sintética (`pipeline/publicar_dataset.py` bloquea ventas reales) |
| Precio muy alto para una tiendita | El plan piloto gratuito y la referencia de $50 del profe marcan el piso. Se ajusta con las primeras 5 tiendas |
| Competencia de puntos de venta comerciales | Esos registran; este analiza (pronóstico, precios de mercado, eventos locales). Es lo que el profe señaló que falta en las pymes de Colima |

## Siguiente paso

1. **Jueves 3:** visita a la tienda piloto. Preguntar disposición de pago y qué módulo le sirve más.
2. Conseguir una **carta o video** del dueño diciendo que lo usaría (bono de +5 en E4).
3. Correr el pipeline con sus ventas reales (`pos_cliente`) y ver si los hallazgos se sostienen.
