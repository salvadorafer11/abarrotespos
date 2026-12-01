"""Fotos de productos: web scraping de Open Food Facts y fotos propias del dueño.

Open Food Facts es una base de datos abierta de productos; sus fotos se publican bajo CC BY-SA
3.0. Para cada producto del catálogo con código de barras:
1. Se lee la página pública del producto, https://world.openfoodfacts.org/product/<código>.
   Su robots.txt solo prohíbe /api, /cgi y /facets, así que la página sí se puede leer (el
   ExtractorEtico lo comprueba en cada petición). El buscador de OFF prohíbe todo a los robots,
   por eso no se usa: el dueño da el código de barras (lo teclea o lo lee con un lector).
2. De la página se toma la foto frontal (la etiqueta <img id="og_image">, 400 px) y el nombre.
3. La foto se valida (que de verdad sea una imagen) y se guarda en data/imagenes/off/ con un
   .meta.json: URL de la página y de la foto, licencia, atribución, fecha y SHA-256.

Por qué no las tiendas: Soriana prohíbe en sus términos la extracción automática y sus fotos
tienen derechos de autor; Open Food Facts las publica con licencia libre.

Las fotos propias del dueño (data/imagenes/locales/) se limpian antes de guardarse: se quita
el EXIF (puede traer la ubicación GPS del celular) y se reducen a 800 px.

Uso:  python -m extractores.imagenes_productos            # trae las que faltan
      python -m extractores.imagenes_productos --todas    # vuelve a traer todas
"""

import csv
import hashlib
import io
import json
import re
import sys
import unicodedata

import requests

from extractores import bronce, config
from extractores.base import ExtractorEtico

CODIGOS = config.DIR_IMAGENES / "codigos.csv"
LADO_MAXIMO = 800  # px, fotos propias
PESO_MAXIMO = 8 * 1024 * 1024  # bytes que se aceptan al subir una foto


def clave_archivo(producto):
    """Nombre de archivo del producto: 'Azúcar estándar 1 kg' -> 'azucar_estandar_1_kg'."""
    texto = unicodedata.normalize("NFKD", producto)
    texto = "".join(c for c in texto if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "_", texto).strip("_")


def codigo_valido(codigo):
    """Código de barras EAN/UPC: solo dígitos, de 8 a 14."""
    return bool(re.fullmatch(r"\d{8,14}", str(codigo).strip()))


# --- Códigos de barras del catálogo (los captura el dueño en el tablero) -------------------
def leer_codigos(archivo=None):
    archivo = archivo or CODIGOS
    if not archivo.exists():
        return {}
    with open(archivo, encoding="utf-8", newline="") as f:
        return {fila["producto"]: fila["codigo_barras"] for fila in csv.DictReader(f)
                if codigo_valido(fila.get("codigo_barras", ""))}


def guardar_codigo(producto, codigo, archivo=None):
    """Guarda (o borra, con codigo vacío) el código de barras de un producto."""
    archivo = archivo or CODIGOS
    codigo = str(codigo).strip()
    if codigo and not codigo_valido(codigo):
        raise ValueError("El código de barras debe tener de 8 a 14 dígitos")
    codigos = leer_codigos(archivo)
    if codigo:
        codigos[producto] = codigo
    else:
        codigos.pop(producto, None)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    with open(archivo, "w", encoding="utf-8", newline="") as f:
        escritor = csv.writer(f, lineterminator="\n")
        escritor.writerow(["producto", "codigo_barras"])
        escritor.writerows(sorted(codigos.items()))


# --- Web scraping de la página del producto -------------------------------------------------
def foto_de_la_pagina(html):
    """(URL de la foto frontal, nombre del producto) leídos del HTML de la página de OFF."""
    etiqueta = re.search(r'<img[^>]*id="og_image"[^>]*>', html)
    url = re.search(r'src="([^"]+)"', etiqueta.group(0)) if etiqueta else None
    if not url:  # respaldo: cualquier foto frontal de 400 px
        url = re.search(r'(https://images\.openfoodfacts\.org/images/products/[^"\' ]+'
                        r'/front_[a-z]{2}\.\d+\.400\.jpg)', html)
    titulo = re.search(r'<meta[^>]+property="og:title"[^>]+content="([^"]*)"', html)
    return (url.group(1) if url else None), (" ".join(titulo.group(1).split()) if titulo else "")


def es_imagen(contenido):
    """True si los bytes son una imagen que Pillow puede abrir."""
    from PIL import Image
    try:
        with Image.open(io.BytesIO(contenido)) as img:
            img.verify()
        return True
    except Exception:
        return False


def traer_foto(producto, codigo, extractor, destino=None):
    """Descarga la foto de un producto. Devuelve (estado, detalle)."""
    destino = destino or config.DIR_IMAGENES / "off"
    pagina = config.OFF_PRODUCTO.format(codigo=codigo)
    try:  # todas las peticiones pasan por el extractor ético (robots.txt, pausa, reintentos)
        html = extractor.get(pagina).text
    except requests.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            return "no_existe", f"{codigo} no está en Open Food Facts"
        raise
    url, nombre = foto_de_la_pagina(html)
    if not url:
        return "sin_foto", f"{codigo} está en Open Food Facts pero sin foto"
    contenido = extractor.get(url).content
    if not es_imagen(contenido):
        return "error", f"lo que se descargó de {url} no es una imagen"
    destino.mkdir(parents=True, exist_ok=True)
    clave = clave_archivo(producto)
    (destino / f"{clave}.jpg").write_bytes(contenido)
    meta = {"producto": producto, "codigo_barras": codigo, "nombre_off": nombre,
            "url_producto": pagina, "url_imagen": url, "fuente": "openfoodfacts",
            "licencia": config.OFF_LICENCIA_IMAGENES, "atribucion": config.OFF_ATRIBUCION,
            "capturado_utc": bronce.ahora_utc().isoformat(), "bytes": len(contenido),
            "sha256": hashlib.sha256(contenido).hexdigest(),
            "user_agent": config.USER_AGENT}
    (destino / f"{clave}.meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    return "ok", nombre or producto


def capturar(codigos=None, reemplazar=False, extractor=None, destino=None, avance=None):
    """Trae las fotos de los productos con código de barras. Devuelve {producto: (estado,
    detalle)}. `avance(i, total, producto)` se llama antes de cada producto (para el tablero)."""
    destino = destino or config.DIR_IMAGENES / "off"
    codigos = leer_codigos() if codigos is None else codigos
    pendientes = {p: c for p, c in codigos.items()
                  if reemplazar or not (destino / f"{clave_archivo(p)}.jpg").exists()}
    ex = extractor or ExtractorEtico(pausa=2.0, timeout=60)
    resultados = {}
    for i, (producto, codigo) in enumerate(sorted(pendientes.items()), start=1):
        if avance:
            avance(i, len(pendientes), producto)
        try:
            resultados[producto] = traer_foto(producto, codigo, ex, destino)
        except Exception as e:  # una falla no detiene a los demás productos
            resultados[producto] = ("error", str(e)[:200])
    return resultados


# --- Fotos propias del dueño -------------------------------------------------------------------
def guardar_foto_propia(producto, contenido, destino=None):
    """Guarda la foto que sube el dueño: sin EXIF (puede traer GPS), girada según su EXIF,
    en JPEG y con el lado mayor de 800 px como máximo. Devuelve la ruta."""
    from PIL import Image, ImageOps
    if len(contenido) > PESO_MAXIMO:
        raise ValueError("La foto pesa más de 8 MB")
    if not es_imagen(contenido):
        raise ValueError("El archivo no es una imagen")
    destino = destino or config.DIR_IMAGENES / "locales"
    destino.mkdir(parents=True, exist_ok=True)
    with Image.open(io.BytesIO(contenido)) as original:
        img = ImageOps.exif_transpose(original).convert("RGB")
    img.thumbnail((LADO_MAXIMO, LADO_MAXIMO))
    ruta = destino / f"{clave_archivo(producto)}.jpg"
    img.save(ruta, "JPEG", quality=85, optimize=True)  # sin exif=: no se copia el EXIF
    meta = {"producto": producto, "fuente": "foto propia",
            "subido_utc": bronce.ahora_utc().isoformat(), "ancho": img.width, "alto": img.height}
    (destino / f"{clave_archivo(producto)}.meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return ruta


def quitar_foto_propia(producto, destino=None):
    destino = destino or config.DIR_IMAGENES / "locales"
    for ext in (".jpg", ".meta.json"):
        (destino / f"{clave_archivo(producto)}{ext}").unlink(missing_ok=True)


def foto_de(producto, base=None):
    """La foto que se muestra: la propia gana a la de Open Food Facts. {ruta, origen, meta} o
    None (entonces el tablero usa el dibujo del producto)."""
    base = base or config.DIR_IMAGENES
    for carpeta, origen in (("locales", "propia"), ("off", "openfoodfacts")):
        ruta = base / carpeta / f"{clave_archivo(producto)}.jpg"
        if ruta.exists():
            meta_ruta = ruta.with_suffix("").with_suffix(".meta.json")
            meta = (json.loads(meta_ruta.read_text(encoding="utf-8"))
                    if meta_ruta.exists() else {})
            return {"ruta": ruta, "origen": origen, "meta": meta}
    return None


def main():
    inicio = bronce.ahora_utc()
    fila = {"ejecucion_id": bronce.id_ejecucion(), "disparador": bronce.disparador(),
            "fuente": "openfoodfacts", "inicio_utc": inicio.isoformat()}
    try:
        resultados = capturar(reemplazar="--todas" in sys.argv)
        ok = sum(1 for estado, _ in resultados.values() if estado == "ok")
        fila.update(estado="success", registros=ok,
                    mensaje=f"{ok} fotos de {len(resultados)} productos con código")
    except Exception as e:
        resultados = {}
        fila.update(estado="failure", registros=0, mensaje=str(e)[:300])
    fin = bronce.ahora_utc()
    fila.update(fin_utc=fin.isoformat(), duracion_s=round((fin - inicio).total_seconds(), 2))
    bronce.registrar(fila)
    for producto, (estado, detalle) in sorted(resultados.items()):
        print(f"{estado:10} {producto}: {detalle}")
    print(json.dumps(fila, ensure_ascii=False))


if __name__ == "__main__":
    main()
