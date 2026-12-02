"""Pruebas del cierre de la auditoría cruzada (hallazgos H4, H5 y H6 del equipo de Elías)."""

import json

import pandas as pd
import pytest

from pipeline import publicar_dataset as pub
from pipeline.ejecutar import oro


def _oro_minimo(directorio, fuente="pos_demo"):
    for nombre in pub.PUBLICABLES:
        pd.DataFrame({"fecha": ["2026-01-01"], "venta": [10.0], "fuente": [fuente]}).to_csv(
            directorio / f"{nombre}.csv", index=False)


def test_h4_ventas_diarias_conserva_linaje_del_clima():
    ventas = pd.DataFrame({
        "ticket": ["T1", "T2"], "fecha": pd.to_datetime(["2026-01-01"] * 2),
        "producto": ["A", "B"], "categoria": ["x", "y"], "piezas": [1, 2],
        "precio_unitario": [10.0, 5.0], "costo_unitario": [7.0, 3.0],
        "forma_pago": ["contado", "fiado"], "cliente_fiado": ["", "F001"], "evento": ["", ""],
        "fuente": ["pos_demo"] * 2, "archivo_bronce": ["tickets.csv.gz"] * 2,
        "capturado_utc": ["2026-01-02T00:00:00+00:00"] * 2})
    clima = pd.DataFrame({"fecha": pd.to_datetime(["2026-01-01"]), "temp_max_c": [31.0],
                          "temp_min_c": [18.0], "lluvia_mm": [0.0], "fuente": ["open_meteo"],
                          "archivo_bronce": ["clima_2026.json.gz"],
                          "capturado_utc": ["2026-01-03T00:00:00+00:00"]})
    diarias = oro(ventas, clima)["ventas_diarias"]
    fila = diarias.iloc[0]
    assert fila["fuente"] == "pos_demo"                 # linaje de las ventas intacto
    assert fila["clima_fuente"] == "open_meteo"         # y el del clima, aparte
    assert fila["clima_archivo_bronce"] == "clima_2026.json.gz"
    assert fila["clima_capturado_utc"].startswith("2026-01-03")


def test_h5_no_publica_ventas_reales(tmp_path):
    origen, destino = tmp_path / "oro", tmp_path / "publicado"
    origen.mkdir()
    _oro_minimo(origen, fuente="pos_cliente")
    with pytest.raises(pub.PublicacionBloqueada, match="pos_cliente"):
        pub.main(oro=origen, destino=destino)
    assert not destino.exists()


def test_h6_tabla_faltante_no_toca_el_paquete_anterior(tmp_path):
    origen, destino = tmp_path / "oro", tmp_path / "publicado"
    origen.mkdir()
    destino.mkdir()
    (destino / "ventas_diarias.csv").write_text("anterior\n")
    _oro_minimo(origen)
    (origen / "ventas_por_evento.csv").unlink()
    with pytest.raises(pub.PublicacionBloqueada, match="ventas_por_evento"):
        pub.main(oro=origen, destino=destino)
    assert (destino / "ventas_diarias.csv").read_text() == "anterior\n"


def test_h6_publicacion_completa_no_deja_csv_viejos(tmp_path):
    origen, destino = tmp_path / "oro", tmp_path / "publicado"
    origen.mkdir()
    destino.mkdir()
    (destino / "tabla_retirada.csv").write_text("vieja\n")
    _oro_minimo(origen)
    pub.main(oro=origen, destino=destino)
    csvs = {p.stem for p in destino.glob("*.csv")}
    manifiesto = json.loads((destino / "manifiesto.json").read_text(encoding="utf-8"))
    assert csvs == set(pub.PUBLICABLES) == set(manifiesto["tablas"])
    assert not (tmp_path / "publicado.tmp").exists()
