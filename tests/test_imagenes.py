"""Pruebas sin red de las fotos de productos: Open Food Facts y fotos propias del dueño."""

import io

import pytest
import requests
from PIL import Image

from extractores import imagenes_productos as ip


def jpeg(ancho=1600, alto=1200, exif=True):
    """Bytes de una foto JPEG; con exif=True trae una ubicación GPS falsa, como un celular."""
    img = Image.new("RGB", (ancho, alto), (200, 30, 30))
    salida = io.BytesIO()
    if exif:
        datos = Image.Exif()
        datos[0x010F] = "Telefono de prueba"  # fabricante
        datos[0x8825] = {1: "N", 2: (19.0, 15.0, 0.0)}  # GPSInfo
        img.save(salida, "JPEG", exif=datos)
    else:
        img.save(salida, "JPEG")
    return salida.getvalue()


def test_nombres_de_archivo_y_codigos():
    assert ip.clave_archivo("Azúcar estándar 1 kg") == "azucar_estandar_1_kg"
    assert ip.clave_archivo("Refresco cola 2.5 L") == "refresco_cola_2_5_l"
    assert ip.codigo_valido("7501020564402") and ip.codigo_valido("12345678")
    assert not ip.codigo_valido("75010") and not ip.codigo_valido("7501-020")


def test_codigos_se_guardan_y_borran(tmp_path):
    archivo = tmp_path / "codigos.csv"
    ip.guardar_codigo("Leche entera 1 L", "7501020564402", archivo)
    ip.guardar_codigo("Arroz 1 kg", "7501000111111", archivo)
    assert ip.leer_codigos(archivo) == {"Leche entera 1 L": "7501020564402",
                                        "Arroz 1 kg": "7501000111111"}
    ip.guardar_codigo("Arroz 1 kg", "", archivo)  # vacío = borrar
    assert ip.leer_codigos(archivo) == {"Leche entera 1 L": "7501020564402"}
    with pytest.raises(ValueError):
        ip.guardar_codigo("Arroz 1 kg", "abc", archivo)


def test_lee_la_foto_frontal_de_la_pagina():
    html = ('<meta property="og:title" content="Leche  Lala – 1 L">'
            '<img style="x" id="og_image" class="product_image" '
            'src="https://images.openfoodfacts.org/images/products/750/102/056/4402/front_es.3.400'
            '.jpg" width="400">')
    url, nombre = ip.foto_de_la_pagina(html)
    assert url.endswith("/front_es.3.400.jpg") and nombre == "Leche Lala – 1 L"
    assert ip.foto_de_la_pagina("<html>sin foto</html>") == (None, "")


class _Respuesta:
    def __init__(self, texto="", contenido=b"", estado=200):
        self.text, self.content, self.status_code = texto, contenido, estado


class _ExtractorFalso:
    """Sustituye al ExtractorEtico: responde sin red y anota qué se pidió."""

    def __init__(self, paginas):
        self.paginas, self.pedidas = paginas, []

    def get(self, url, **_):
        self.pedidas.append(url)
        respuesta = self.paginas[url]
        if respuesta.status_code == 404:
            raise requests.HTTPError(response=respuesta)
        return respuesta


def test_trae_fotos_y_reporta_las_que_no_existen(tmp_path):
    foto = "https://images.openfoodfacts.org/images/products/1/front_es.1.400.jpg"
    ex = _ExtractorFalso({
        "https://world.openfoodfacts.org/product/7501020564402":
            _Respuesta(f'<img id="og_image" src="{foto}">'),
        foto: _Respuesta(contenido=jpeg(400, 300, exif=False)),
        "https://world.openfoodfacts.org/product/7501000111111": _Respuesta(estado=404),
    })
    resultados = ip.capturar({"Leche entera 1 L": "7501020564402",
                              "Arroz 1 kg": "7501000111111"}, extractor=ex, destino=tmp_path)
    assert resultados["Leche entera 1 L"][0] == "ok"
    assert resultados["Arroz 1 kg"][0] == "no_existe"
    assert (tmp_path / "leche_entera_1_l.jpg").exists()
    meta = (tmp_path / "leche_entera_1_l.meta.json").read_text(encoding="utf-8")
    assert "CC BY-SA 3.0" in meta and "sha256" in meta and "7501020564402" in meta
    # Si ya hay foto, no se vuelve a pedir (salvo con reemplazar=True).
    ex.pedidas.clear()
    ip.capturar({"Leche entera 1 L": "7501020564402"}, extractor=ex, destino=tmp_path)
    assert ex.pedidas == []


def test_foto_propia_sin_ubicacion_y_reducida(tmp_path):
    original = jpeg()
    assert Image.open(io.BytesIO(original)).getexif()  # la de prueba sí trae EXIF
    ruta = ip.guardar_foto_propia("Leche entera 1 L", original, destino=tmp_path)
    with Image.open(ruta) as guardada:
        assert max(guardada.size) == ip.LADO_MAXIMO
        assert not guardada.getexif()  # sin fabricante ni GPS
    with pytest.raises(ValueError):
        ip.guardar_foto_propia("Leche entera 1 L", b"no soy una foto", destino=tmp_path)


def test_la_foto_propia_gana_y_se_puede_quitar(tmp_path):
    (tmp_path / "off").mkdir()
    (tmp_path / "off" / "arroz_1_kg.jpg").write_bytes(jpeg(10, 10, exif=False))
    assert ip.foto_de("Arroz 1 kg", base=tmp_path)["origen"] == "openfoodfacts"
    ip.guardar_foto_propia("Arroz 1 kg", jpeg(50, 50), destino=tmp_path / "locales")
    assert ip.foto_de("Arroz 1 kg", base=tmp_path)["origen"] == "propia"
    ip.quitar_foto_propia("Arroz 1 kg", destino=tmp_path / "locales")
    assert ip.foto_de("Arroz 1 kg", base=tmp_path)["origen"] == "openfoodfacts"
    assert ip.foto_de("Cloro 1 L", base=tmp_path) is None  # sin foto: el tablero usa el dibujo
