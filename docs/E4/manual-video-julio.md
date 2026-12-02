# Manual del video para Julio · paso a paso

Dos videos distintos, los dos para el viernes. **No hace falta instalar nada** que no tengas: todo se hace con lo que Windows 11 ya trae.

---

## Video A · "Plan B" de la demo (90 segundos, interno)

Este no se publica; es el respaldo para el Demo Day, por si la demo en vivo falla. Pantalla + voz, sin cara.

### Lo que tienes que grabar

Tres cosas, en este orden, con el **AbarrotesPOS instalado** (bájalo de Releases → *instalador*, o desde la carpeta de Ángel).

| # | Qué haces | Qué se oye (tú narras en vivo) |
|---|---|---|
| 1 | Abres AbarrotesPOS desde el escritorio. Esperas a que aparezca el tablero en Edge | "El sistema abre como una app normal, sin terminal y sin internet" |
| 2 | Vuelves a la ventana de AbarrotesPOS, aprietas **"Cerrar la caja del día (demo)"**. Esperas los 2 o 3 segundos a que termine | "Llegan los tickets del día, 3 vienen con errores a propósito: una hora inválida, 120 piezas y una venta abajo del costo" |
| 3 | En la ventana aparecen los 3 rechazos. Dejas 3 segundos para que se vean. Luego vuelves al tablero en Edge, aprietas **R** y señalas en la vista "Venta" el día nuevo | "Los 3 malos caen en cuarentena con su motivo, los buenos pasan y el día nuevo aparece en el tablero" |

### Cómo grabar (sin bajar nada)

1. Abre AbarrotesPOS y deja todo listo **antes** de grabar.
2. Presiona **Windows + Alt + R**. Empieza la grabación (Xbox Game Bar, viene en Windows 10 y 11).
3. Haz los tres pasos de arriba, hablando como si se lo explicaras a alguien.
4. Para detenerla: **Windows + Alt + R** otra vez.
5. El video queda en **Videos\Capturas**, con nombre tipo `AbarrotesPOS … .mp4`.

**Si no aparece la barra:** Configuración → Juegos → Xbox Game Bar → actívala. Si tampoco, instala **OBS Studio** desde obsproject.com (gratis), modo "Capture display" y botón de grabar.

### Trucos

- **Baja el volumen del sistema** para que no se oigan notificaciones de WhatsApp o Discord. Mejor ciérralos.
- Si te trabas narrando, deja un silencio de 2 segundos y sigue: luego recortas esa parte.
- Si el primer intento no te gusta, **graba otra vez**. Son 90 segundos, no cuesta.

### Dónde dejarlo

`docs/E4/video/plan-b.mp4` en el repo. Si pesa más de 50 MB, súbelo a Google Drive de tu cuenta de la escuela y pon el link en `docs/E4/ENTREGA.md`. **No lo subas si trae tu cara.**

---

## Video B · Portafolio de 2 minutos (el que pide la rúbrica, +0 a +20)

Este va con la entrega E4 del viernes. Es para enseñárselo a un reclutador, no al profe. **2 minutos exactos, se corta al minuto 2.**

### Guion en voz alta (apréndete el orden, no las frases)

| Tiempo | Qué se ve | Qué dices |
|---|---|---|
| 0:00–0:15 | Tablero, vista **Resumen** | "AbarrotesPOS. Una tiendita de barrio vende todos los días, pero no sabe cuánto gana ni cuánto surtir. Este sistema le contesta tres preguntas con datos reales" |
| 0:15–0:35 | Carpeta `data/bronce` abierta en el Explorador | "Las ventas, el clima, la competencia y 44,844 precios de PROFECO entran a una capa bronce, cada archivo con su SHA-256. Después pasan una puerta de calidad que aparta lo malo con su motivo" |
| 0:35–1:05 | AbarrotesPOS → botón **"Cerrar la caja del día (demo)"** | "El dueño cierra la caja: llegan 200 tickets, 3 con errores a propósito. Los 3 van a cuarentena, los buenos pasan y actualizan el tablero" |
| 1:05–1:30 | Tablero, vista **Pronóstico** | "El sistema pronostica dos semanas con 6 % de error, y detecta que las quincenas en fin de semana dejan 49 % más ganancia, probado con MANOVA" |
| 1:30–1:50 | Tablero, vista **Precios** | "Y compara tus precios contra el mercado: aquí el papel higiénico está 116 % arriba del supermercado. El dueño decide qué hacer" |
| 1:50–2:00 | Pantalla negra con el logo o el título "AbarrotesPOS · github.com/salvadorafer11/abarrotespos" | "AbarrotesPOS. Tres materias, un sistema que ya le sirve a una tienda" |

### Cómo grabar

1. Mismo truco: **Win + Alt + R** o **OBS**.
2. Hazlo de corrido. Si alguna parte sale mal, para la grabación, vuelve a empezar desde el inicio. **No hace falta editar** si lo haces bien de corrido.
3. Para que quepa en 2 minutos justos, **ensaya 2 veces leyendo el guion** cronometrando con el reloj del celular.

### Si quieres editarlo (opcional, 10 minutos)

Usa **Clipchamp**, que ya viene en Windows 11 (Menú → "Clipchamp"). Gratis, sin cuenta.

1. Arrastra el .mp4.
2. Si quieres un título al inicio y al final, **Text** → arriba.
3. Si necesitas cortar un silencio o un error, mueve el cursor a esa parte → **Split** → borra el pedazo.
4. **Export** → 1080p → se guarda como .mp4.

### Dónde dejarlo

`docs/E4/video/portafolio.mp4` en el repo, si cabe. Si pesa más de 100 MB:
1. **YouTube** no listado (sin anuncios, el reclutador lo puede abrir).
2. Pega el link en `docs/E4/ENTREGA.md`, línea del video.

**No muestres tu cara ni la de nadie, ni nombres de tiendas reales.** Son datos de demostración.

---

## Lo otro que te falta (lo del tablero público)

Es gratis, 10 minutos. El PDF del proyecto pide **tablero en línea**:

1. Entra a <https://share.streamlit.io/> y entra con la cuenta de GitHub que ya tienes.
2. **New app** → *From existing repo*.
3. Repo: `salvadorafer11/abarrotespos`. Branch: `main`. **Main file path**: `tablero/app.py`.
4. En **Advanced settings → Python version**: **3.11**.
5. **Deploy**. Tarda unos 3 minutos la primera vez.
6. Streamlit te da una URL tipo `abarrotespos.streamlit.app`. Mándamela y la pongo en `docs/E4/ENTREGA.md`.

Si falla con un paquete, revisa que `requirements.txt` esté completo (ya lo revisé, no debería).

---

## Tu reflexión para la relatoría final (10 minutos de tu tiempo, importante)

Abre `docs/relatoria-final.md`, ve a la **sección 5 "Qué aprendimos"**, busca tu nombre y escribe un párrafo en cada materia. No es un ensayo. Es **lo que de verdad aprendiste** y puedes contar en la defensa si te preguntan. Ejemplos de arranque, no para copiar:

- **Ingeniería de Datos:** "Me tocó el extractor de PROFECO. Lo más difícil fue que PROFECO no tiene datos de Colima, y en vez de inventar probé con Guadalajara y lo documenté. Aprendí que una fuente tiene restricciones (robots.txt, términos de uso) y que hay que respetarlas aunque técnicamente se pueda raspar."
- **Análisis Estadístico:** "Hice el contrato de la capa oro. Verifiqué que los totales cuadran al centavo. Aprendí que una tabla sin contrato se vuelve inservible a los dos sprints."
- **Calidad:** "Encontré un empate no determinista en precios (defecto 5): según la máquina, salía un ganador u otro. Aprendí que un sort sin desempate explícito es una bomba de tiempo en integración continua."

**No lo escriba Claude por ti.** El profe pregunta en la defensa y las palabras tienen que ser las tuyas.

Al final, en la tabla de la sección 2, pon tus horas aproximadas (las tienes en `calidad/tiempo-julio.csv` si lo llenaste).
