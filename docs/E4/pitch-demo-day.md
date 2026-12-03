# Demo Day · miércoles 2 de diciembre · guion de 7 minutos

**Regla del jurado:** 7 minutos de pitch y demo; **al minuto 7 se corta**. Luego vienen 5 minutos de preguntas de los tres docentes **a cualquiera de los tres**. Se califica: pitch 20 (responder las 3 preguntas del cliente con evidencia y en tiempo), demo en vivo 20, preguntas 10.

**No se leen diapositivas.** Cada quien se aprende su bloque en sus palabras. Las cifras de abajo son las que hay que decir.

## Antes de entrar (15 min antes)

- [ ] Laptop con el repo al día: `git checkout main && git pull`
- [ ] `pip install -r requirements-dev.txt` ya hecho
- [ ] `python -m demo.caja_del_dia --deshacer` (deja todo limpio)
- [ ] Terminal grande (Ctrl + rueda), fondo oscuro
- [ ] `streamlit run tablero/app.py` abierto en el navegador, en la vista **Venta**
- [ ] **Plan B:** video del flujo completo en el escritorio (grabarlo hoy en la mañana con OBS o Win + G: la demo de abajo, de principio a fin, 90 s). Si se usa, la demo vale la mitad, pero vale.
- [ ] Celular en silencio

## Guion minuto a minuto

| Tiempo | Quién | Qué se dice (en sus palabras) | Qué se ve |
|---|---|---|---|
| 0:00–0:40 | **Ángel** | "Una tiendita de barrio vende todos los días, pero no sabe cuánto gana, qué producto le deja más ni cuánto surtir para la quincena. Los sistemas de punto de venta registran, pero **no analizan**: eso nos dijo el profe Mónico de las pymes de Colima. AbarrotesPOS le contesta tres cosas al dueño: cuánto vas a vender, qué te deja y dónde estás caro contra el mercado. Y ahora les mostramos por qué le puede creer." | Tablero, vista Resumen |
| 0:40–1:50 | **Julio** · *¿De dónde salen los datos?* | "Cuatro fuentes. **Las ventas** del punto de venta: hoy son una demostración sintética, y así se declara en todo el sistema, porque ningún cliente nos ha dado sus tickets todavía. **El clima** de Open-Meteo, **la competencia** de OpenStreetMap y **44,844 precios** de PROFECO de la zona de Guadalajara, porque PROFECO no levanta precios en Colima. No usamos los sitios de Walmart ni Soriana: lo prohíben en su robots.txt o en sus términos. Cada captura se guarda tal como llegó, con su **huella SHA-256**, y cada número del tablero se rastrea hasta su archivo." | Carpeta `data/bronce` y un `.meta.json` con el SHA |
| 1:50–3:50 | **Julio** opera · **Ángel** narra | **DEMO EN VIVO.** "Es el cierre de la tienda: llega la caja del día." → `python -m demo.caja_del_dia` → "Llegaron 203 tickets, y metimos **3 con errores a propósito**: uno de madrugada, uno con 120 piezas y uno vendido abajo del costo. Entra a bronce con su huella… pasa por la **puerta de calidad**… y los 3 malos se van a **cuarentena con su motivo**, no se borran. Los buenos llegan a la capa oro." → recargar el tablero (tecla **R**) → "Y aquí está el día nuevo en el tablero." | Terminal y luego tablero, vista Venta, con el día nuevo |
| 3:50–5:20 | **Ángel** · *¿Cómo saben que es cierto?* | "No lo presumimos, lo probamos. El **pronóstico**: lo pusimos a adivinar cuatro semanas que nunca vio y se equivocó en promedio **6 % por día**. Probamos seis modelos y no ganó el de menor error: ganó el único cuyos errores ya no tienen patrón (Ljung-Box). Un modelo con patrón en sus errores da márgenes falsos. **El hallazgo:** fin de semana y quincena juntos dejan **49 % más ganancia** que un día normal, más que la suma de los dos (MANOVA, p = 0.006). Y lo que no sabemos también lo decimos: hoy todo sale de datos simulados. Lo primero con un cliente real es correr esto sobre sus tickets." | Tablero, vista **Pronóstico** (banda del 95 % y biplot) |
| 5:20–6:25 | **José Rey** · *¿Por qué confiar en el sistema?* | "Porque nada entra sin pasar pruebas. Cada cambio corre **más de 70 pruebas**, el linter y el pipeline completo en GitHub, y una prueba de **no regresión** contra la versión de antes de optimizar: si un número cambia, el CI se pone en rojo. Medimos la calidad con **ISO 25010 y 25012**. Y nos auditó otro equipo: nos encontró **6 hallazgos y cerramos los 6**, cada uno con su prueba. También los auditamos a ellos. El dataset está publicado con licencia abierta y su ficha técnica." | GitHub: pestaña Actions en verde, `docs/calidad/cierre-auditoria-E3.md` |
| 6:25–7:00 | **Ángel** · cierre de negocio | "Se renta: **$199 al mes** por tienda, con el primer mes gratis como piloto. Operarlo nos cuesta unos **$110 al mes** por tienda, casi todo en soporte, porque la nube es gratuita a esta escala. Con **20 tiendas** son **$1,780 de margen al mes**. Ya se lo presentamos a una tienda de abarrotes de Colima: aceptó la prueba de 30 días y firmó. Gracias." | Tablero, Resumen |

**Si van tarde:** se recorta la parte de fuentes de Julio (1:50 → 1:30), **nunca la demo**.

## Preguntas cruzadas: cada quien debe poder contestar estas

**De Ingeniería de Datos (cualquiera):**
- *¿Qué pasa si una fuente se cae?* → La captura falla, se anota en `calidad/bitacora-captura.csv` y el pipeline sigue con la última captura buena; el tablero dice la fecha de actualización.
- *¿Qué es la capa plata y por qué en Parquet?* → Datos limpios y validados. Parquet la escribe 14 veces más rápido y pesa 17 veces menos (18.6 → 1.1 MB).
- *¿Cuánto mejoró la optimización?* → Tiempo −68 % (1.44 → 0.46 s, t pareada p < 0.0001), memoria −23 %, disco −94 %, mismos resultados (no regresión).
- *¿Por qué Guadalajara y no Colima?* → PROFECO no tiene precios de Colima en 2026; se usa la zona más cercana que sí tiene y se declara.

**De Análisis (cualquiera):**
- *¿Por qué ese modelo de pronóstico?* → El de menor error entre los que dejan residuos de ruido blanco (Ljung-Box p = 0.36). El SARIMAX tenía menos error, pero sus residuos tenían patrón.
- *¿Qué dice el PCA?* → El 61 % de lo que distingue un día de otro es el volumen (tickets, piezas, ganancia). El clima es otra dimensión (20 %) y el fiado una tercera (10 %).
- *¿Por qué MANOVA y no tres ANOVA?* → Una sola prueba que usa la correlación entre tickets, ganancia y fiado; tres ANOVA suben el riesgo de falso positivo a cerca del 14 %. Se lee Pillai porque no hay normalidad multivariada (Mardia y Henze-Zirkler la rechazan).
- *¿Qué tan seguros están?* → Con datos simulados el método está probado; los números de negocio hay que confirmarlos con ventas reales.

**De Calidad (cualquiera):**
- *¿Qué hallazgo de la auditoría fue el más serio?* → Que el publicador podía declarar como sintéticas unas ventas reales. Ahora se bloquea, con su prueba.
- *¿Qué es la no regresión?* → Comparar la capa oro de antes y de después de optimizar, tabla por tabla. Si algo existente cambia, el CI falla.
- *¿Qué mide ISO 25012?* → Calidad de los datos: exactitud, completitud, consistencia, credibilidad, actualidad, trazabilidad…

**De negocio (Ángel, pero todos lo saben):**
- *¿Quién paga y por qué?* → El dueño de la tiendita, porque deja de surtir a ciegas y sabe qué producto le deja. Ver `docs/E4/modelo-negocio.md`.
- *¿Tienen cliente?* → Sí, una tienda piloto: el 2-dic aceptó la prueba de 30 días a $199 al mes y firmó la hoja de acuerdo ([`visita-cliente.md`](visita-cliente.md)). Todavía no paga; eso se confirma al terminar la prueba. Las tiendas que visitamos en frío antes no aceptaron; lo decimos tal cual.
