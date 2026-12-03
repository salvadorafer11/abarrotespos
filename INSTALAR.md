# Instalar y correr AbarrotesPOS en cualquier computadora

Guía para dejarlo funcionando **a la primera**, en la laptop del equipo o en la de una tienda.

## En la tableta o el celular de la tienda (Android, iPhone, iPad): un enlace

**https://salvadorafer11.github.io/abarrotespos/**

1. Abre el enlace **una vez con internet** (Chrome en Android, Safari en iPhone o iPad).
2. Instálala como app:
   - **Android:** menú **⋮ → Instalar app** (o *Agregar a pantalla principal*), o el botón **Instalar** en la pestaña *Más*.
   - **iPhone / iPad:** botón **Compartir ⬆︎ → Agregar a inicio**.
3. Ya queda un ícono **Mi tienda** en el inicio. Abre y funciona **sin internet**: el resumen, el pronóstico de 14 días, los precios contra PROFECO, el registro de ventas y el **cierre de caja**.

Las ventas que registra la dueña se guardan **solo en ese aparato** (no se suben a internet). En *Más → Descargar mis ventas* salen en un CSV con el formato de la plantilla, listo para *Cargar ventas de la tienda…* en el instalador o para `python -m extractores.ventas_cliente`. Con internet, la app toma sola los números nuevos que publica el flujo **App de la tienda** (`.github/workflows/app.yml`).

> La app es una PWA (página web instalable): no pasa por Play Store ni App Store, se actualiza sola y pesa menos de 1 MB. El código está en [`pwa/`](pwa/).

## Lo más fácil en computadora: el instalador de Windows (sin instalar nada más)

1. Baja **`AbarrotesPOS-Instalador-<versión>.exe`** de GitHub → **Releases → instalador**. Siempre es la versión más nueva, porque se arma sola con cada cambio que entra a `main`.
2. Doble clic → **Siguiente → Instalar**. No pide administrador y trae su propio Python adentro.
3. Abre **AbarrotesPOS** desde el escritorio. Se abre una ventana con botones y, a los pocos segundos, el tablero:

   | Botón | Qué hace |
   |---|---|
   | Abrir tablero | Abre el tablero como app (Edge en modo aplicación) |
   | Cerrar la caja del día (demo) | La demo en vivo: tickets nuevos, 3 con error que se van a cuarentena |
   | Cargar ventas de la tienda… | Elige el CSV con las ventas reales (plantilla en la carpeta del programa) |
   | Volver a la demo | Quita las ventas reales |
   | Actualizar análisis | Recalcula el pronóstico |
   | Salir | Cierra el sistema por completo |

**Requisitos:** Windows 10 u 11 de 64 bits, unos 650 MB libres en disco y unos 400 MB de memoria mientras está abierto. Funciona sin internet. Se desinstala desde *Configuración → Aplicaciones*.

El resto de esta guía es para correrlo desde el código (equipo, Linux o macOS).

## 1. Lo que necesitas (una sola vez)

| Programa | Versión | Dónde |
|---|---|---|
| Python | 3.11, 3.12 o 3.13 | python.org → Downloads. En Windows, **marca la casilla "Add python.exe to PATH"** al instalar |
| Git (opcional) | cualquiera | git-scm.com. Si no lo tienes, baja el ZIP del repositorio |
| Internet | solo la primera vez | Para instalar las librerías (unos 300 MB) |

Para comprobarlo, abre una terminal (Windows: tecla Windows → "cmd") y escribe `python --version`. Debe salir `Python 3.11.x` o más nuevo.

## 2. Bajar el proyecto

```bash
git clone https://github.com/salvadorafer11/abarrotespos.git
cd abarrotespos
```

Sin Git: en GitHub, botón verde **Code → Download ZIP**, descomprime y entra a la carpeta.

## 3. Arrancar (un solo comando)

| Sistema | Qué hacer |
|---|---|
| **Windows** | Doble clic en **`iniciar.bat`**, o en la terminal: `iniciar.bat` |
| Linux / macOS | `./iniciar.sh` |

La primera vez instala todo en una carpeta `.venv`, sin tocar el resto de la computadora. Tarda **1 a 3 minutos**. Después:

1. Corre el pipeline: bronce → puerta de calidad → plata → oro.
2. **Abre el tablero en el navegador**, en `http://localhost:8501`.
3. Para cerrarlo: **Ctrl + C** en la ventana de la terminal.

De la segunda vez en adelante abre en unos segundos.

## 4. Lo que vas a ver

Un tablero con nueve vistas: Resumen, Informe del mes, Venta, Productos, Precios, Catálogo, Competencia, Clima y crédito, y **Pronóstico**.

Mientras no haya ventas reales, todo sale de la **demostración** (`pos_demo`): una tienda simulada del 1-ene-2025 al 15-nov-2026. El tablero lo avisa.

## 5. Demo en vivo: "cerrar la caja del día"

```bash
iniciar.bat demo                       # Windows: igual que arriba, más la demo
./iniciar.sh demo                      # Linux / macOS
# o, con el tablero ya abierto, en otra terminal:
.venv\Scripts\python -m demo.caja_del_dia            # Windows
.venv/bin/python -m demo.caja_del_dia                # Linux / macOS
```

Llegan unos 200 tickets del día siguiente; **3 traen errores a propósito** y se van a cuarentena con su motivo. Recarga el tablero (tecla **R**) y aparece el día nuevo.

Para dejarlo como estaba: `python -m demo.caja_del_dia --deshacer`.

## 6. Con las ventas reales de una tienda

1. Exporta las ventas de su punto de venta, o captúralas en Excel, con estas columnas. La plantilla está en `docs/cliente/plantilla_ventas.csv`.

   | Obligatorias | Opcionales (si faltan, se rellenan) |
   |---|---|
   | `fecha`, `producto`, `piezas`, `precio_unitario`, `costo_unitario` | `ticket`, `hora` (12), `categoria`, `forma_pago` (contado/fiado), `cliente_fiado`, `evento` |

   También entiende `cantidad`, `precio`, `costo`, `folio` y `cliente`. En Excel: **Guardar como → CSV UTF-8**.
2. Cárgalas:
   ```bash
   .venv\Scripts\python -m extractores.ventas_cliente ventas.csv      # Windows
   ```
3. Abre el tablero (`iniciar.bat`). Ya muestra las ventas de la tienda.
4. Para el pronóstico y el mapa con sus datos (hacen falta varias semanas de ventas):
   ```bash
   .venv\Scripts\python -m laboratorio.pronostico
   .venv\Scripts\python -m laboratorio.multivariado
   ```
5. Para volver a la demo: `.venv\Scripts\python -m extractores.ventas_cliente --quitar`

**Privacidad.** Los nombres de clientes con fiado se cambian solos por claves F001, F002…. Las ventas reales se quedan en `data/bronce/pos_cliente/`, que **nunca se sube** a GitHub. Aun así, **no hagas commit de `data/oro/` mientras tengas cargadas ventas reales**: primero `--quitar`. El publicador de datos abiertos las rechaza.

## 7. Comprobar que todo está bien (equipo)

```bash
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest -q        # más de 75 pruebas, todas en verde
.venv\Scripts\python -m ruff check .     # "All checks passed!"
```

## Si algo falla

| Mensaje | Solución |
|---|---|
| `No encuentro Python` / `'python' no se reconoce` | Reinstala Python marcando **Add python.exe to PATH**, cierra y abre la terminal |
| Error al instalar `geopandas` o `pyarrow` | Usa Python 3.11 a 3.13 (no 3.14) y vuelve a correr. Si persiste, borra la carpeta `.venv` e intenta otra vez |
| El navegador no abre | Abre a mano `http://localhost:8501` |
| `Port 8501 is already in use` | Ya hay un tablero abierto: ciérralo con Ctrl + C, o usa `... streamlit run tablero/app.py --server.port 8502` |
| `Faltan columnas obligatorias` al cargar ventas | Revisa los nombres contra la plantilla `docs/cliente/plantilla_ventas.csv` |
| Acentos raros en el CSV | En Excel, guarda como **CSV UTF-8** |
| Sin internet | Funciona con la última captura guardada. Solo las capturas nuevas (clima, precios) necesitan red |
