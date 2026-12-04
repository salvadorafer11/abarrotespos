# Guion de la demostración en la tienda (25 minutos)

Para la visita a la tienda piloto. Complementa [`visita-preparacion.md`](visita-preparacion.md), que trae el antes, el después y la grabación.

**Regla de oro:** ella habla más que tú. Muestra solo lo que responde a lo que ella dijo que le preocupa.

## Antes de entrar

- [ ] Laptop cargada con **AbarrotesPOS abierto** (icono del escritorio) y el tablero en pantalla
- [ ] Probado **sin internet**
- [ ] Plantilla de ventas abierta en Excel (`plantilla_ventas.csv`, en la carpeta del programa)
- [ ] Libreta y pluma para anotar lo que diga
- [ ] Celular con el prototipo de respaldo

## 1. Saludo y encuadre (2 min)

> "Gracias por el tiempo. Le vengo a enseñar un sistema que hicimos en la escuela para tiendas como la suya. No le vengo a vender nada hoy: quiero que me diga con toda confianza qué le serviría y qué no. Si algo no le late, eso también me sirve."

## 2. Que ella cuente (8 min): preguntar y callarse

1. "¿Cómo lleva sus ventas ahorita: libreta, Excel, de memoria?"
2. "Al final de la semana, ¿sabe cuánto le quedó de ganancia?"
3. "¿Qué producto cree que le deja más? ¿Y cuál vende más?" *(anota las dos; casi nunca coinciden)*
4. "¿Hay días en que se le acaba la mercancía? ¿Cuáles?"
5. "¿Fía? ¿Cómo lleva quién le debe?"
6. "Lo que más trabajo le da del negocio, ¿qué es?"

**Anota sus palabras tal cual.** Lo que diga en la pregunta 6 es lo primero que le enseñas.

## 3. Demostración, pantalla por pantalla (10 min)

Empieza por la pantalla que contesta lo que dijo en la pregunta 6, y sigue el orden que convenga:

| Si le preocupa… | Abre | Qué decir | Pregunta para ella |
|---|---|---|---|
| Cuánto gana | **Resumen** | "Esto es lo que vendió el mes y **lo que le quedó**, ya descontado lo que le costó la mercancía." | "¿Usted sabe cuánto le queda al mes?" |
| Qué producto le conviene | **Productos** | "No el que más vende: **el que más le deja**. Aquí casi siempre hay sorpresas." | "¿Le sorprende alguno?" |
| Cuánto surtir | **Pronóstico** | "Esto es lo que va a vender las próximas dos semanas. La línea es lo más probable y la sombra es entre qué valores cae. Lo probamos con 4 semanas que no conocía y se equivocó 6 % por día." | "¿Cuándo surte usted? ¿Le serviría saberlo antes?" |
| Días fuertes | **Venta** | "La quincena y el fin de semana suben la venta, y **juntos le suben casi 50 % la ganancia**. Ese día no se puede quedar sin refresco." | "¿Le pasa que se le acaba algo en quincena?" |
| Precios | **Precios** | "Aquí ve si su precio está arriba o abajo del súper, con datos de PROFECO." | "¿Cómo decide usted el precio?" |
| Fiado | **Clima y crédito** | "Cuánto le deben y quién. Los clientes salen con clave, nunca con nombre." | "¿Cuánto calcula que le deben ahorita?" |
| Errores al anotar | Botón **"Cerrar la caja del día (demo)"** | "Si alguien anota mal, por ejemplo 120 piezas o una venta a las 3 de la mañana, el sistema no lo cuenta: lo aparta y le dice por qué." | "¿Le ha pasado que no le cuadra la caja?" |

**El momento que más convence.** Si te da aunque sea 10 ventas de su libreta, captúrenlas juntos en la plantilla de Excel. Luego: **Guardar como → CSV UTF-8**, botón **"Cargar ventas de la tienda…"**, recargar el tablero (tecla R).

> "Y estas ya son **sus** ventas."

Al terminar: botón **"Volver a la demo"**.

## 4. Su reacción (4 min)

1. "¿Esto le serviría? ¿Qué parte, sobre todo?"
2. "¿Qué le falta para que lo usara de verdad?"
3. "¿Qué le sobra o le parece complicado?"
4. "Si lo usara, ¿cuánto le parecería justo pagar al mes?" Si pregunta: "La idea es $199 y el primer mes gratis". **Anota lo que ella diga, aunque sea menos.**

## 5. Cierre (1 min)

> "Muchas gracias, de verdad me ayuda mucho. ¿Me dejaría grabar 30 segundos su opinión, solo su voz o sus manos, sin su cara ni el nombre de la tienda? O si prefiere, me escribe unas líneas con lo que le pareció."

Ver [`visita-preparacion.md`](visita-preparacion.md#grabación-bono-de-cliente-real-5).

## Si algo falla en la laptop

| Problema | Qué hacer |
|---|---|
| El tablero no abre | Botón **"Abrir tablero"** en la ventana de AbarrotesPOS |
| La ventana dice "No arrancó" | Cerrar y volver a abrir. Si sigue, usar el prototipo del celular |
| No hay laptop | La app en el celular: https://salvadorafer11.github.io/abarrotespos/ (funciona sin internet) |

## Qué NO hacer

- No leer este guion frente a ella: apréndete el orden, no las frases.
- No explicar cómo está hecho (Python, pipeline, ISO): a ella le importa qué le resuelve.
- No prometer cosas que el sistema no hace (inventario automático, facturación, conexión con su báscula).
- No discutir si algo no le gusta. Se anota y se agradece.
