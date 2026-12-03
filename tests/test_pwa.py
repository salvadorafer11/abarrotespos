"""La app de la tienda (pwa/) se arma con datos válidos y completos desde la capa oro."""
import json
from pathlib import Path

import pytest

from pwa import exportar as exp
from pwa import hacer_iconos

RAIZ = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def datos(tmp_path_factory):
    destino = tmp_path_factory.mktemp("pwa") / "datos.json"
    original = exp.SALIDA
    exp.SALIDA = destino
    try:
        d = exp.exportar()
    finally:
        exp.SALIDA = original
    assert json.loads(destino.read_text(encoding="utf-8")) == d
    return d


def test_trae_todo_lo_que_pinta_la_app(datos):
    claves = ["resumen", "ventas_dias", "pronostico", "productos", "precios",
              "dias_semana", "eventos"]
    for clave in claves:
        assert datos[clave], clave
    assert set(datos["resumen"]) == {"actual", "anterior"}
    assert len(datos["dias_semana"]) == 7
    assert datos["dias_semana"][0]["d"] == "lunes"


def test_pronostico_con_rango_valido(datos):
    assert len(datos["pronostico"]) == 14
    for dia in datos["pronostico"]:
        assert dia["min"] <= dia["v"] <= dia["max"]


def test_error_del_modelo_elegido(datos):
    # el que se eligió en el análisis: menor RMSE con residuos de ruido blanco
    assert datos["error_pronostico"] == pytest.approx(6.1, abs=0.05)


def test_demo_marcada_y_sin_datos_personales(datos):
    assert datos["es_demo"] is True
    assert datos["fuente"] == ["pos_demo"]
    texto = json.dumps(datos, ensure_ascii=False)
    assert "cliente_fiado" not in texto


def test_productos_ordenados_por_ganancia(datos):
    g = [p["g"] for p in datos["productos"]]
    assert g == sorted(g, reverse=True)


def test_iconos(tmp_path, monkeypatch):
    monkeypatch.setattr(hacer_iconos, "CARPETA", tmp_path)
    im = hacer_iconos.dibujo(True, k=1.7)
    assert im.size == (512, 512)
    assert im.getpixel((5, 5))[:3] == hacer_iconos.AZUL      # fondo completo para "maskable"


def test_archivos_de_la_app():
    sw = (RAIZ / "pwa" / "sw.js").read_text(encoding="utf-8")
    manifiesto = json.loads((RAIZ / "pwa" / "manifest.webmanifest").read_text(encoding="utf-8"))
    for icono in manifiesto["icons"]:
        assert (RAIZ / "pwa" / icono["src"]).exists()
        # el service worker lo guarda para usarse sin internet
        assert f'"./{icono["src"]}"' in sw
    assert manifiesto["display"] == "standalone"
