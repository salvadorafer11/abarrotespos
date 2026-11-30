"""Contratos de las siete salidas de oro de bcd64a2, con entradas en memoria."""

import pandas as pd
import pytest

from pipeline.ejecutar import oro

LINAJE = {
    "fuente": "pos_demo",
    "archivo_bronce": "fixture.csv.gz",
    "capturado_utc": "2026-11-23T00:00:00+00:00",
}


@pytest.fixture
def ventas():
    # T0000001 y T0000002 tienen dos renglones cada uno; T0000003 es de contado.
    filas = [
        ("T0000001", "2025-01-31", "Arroz", "basicos", 2, 10.0, 6.0, "contado", "", ""),
        ("T0000001", "2025-01-31", "Leche", "lacteos", 1, 20.0, 11.0, "contado", "", ""),
        ("T0000002", "2025-02-02", "Arroz", "basicos", 3, 10.0, 6.0, "fiado", "F001", "cabalgata"),
        ("T0000002", "2025-02-02", "Leche", "lacteos", 1, 20.0, 11.0, "fiado", "F001", "cabalgata"),
        ("T0000003", "2025-02-02", "Arroz", "basicos", 1, 10.0, 6.0, "contado", "", "cabalgata"),
    ]
    columnas = [
        "ticket", "fecha", "producto", "categoria", "piezas", "precio_unitario",
        "costo_unitario", "forma_pago", "cliente_fiado", "evento",
    ]
    tabla = pd.DataFrame(filas, columns=columnas).assign(**LINAJE)
    tabla["fecha"] = pd.to_datetime(tabla["fecha"])
    return tabla


def comprobar_tabla(actual, esperada, clave):
    esperada = esperada.assign(**LINAJE)
    assert set(actual.columns) == set(esperada.columns)
    assert not actual.columns.has_duplicates
    assert not actual.duplicated(clave).any()
    # Los nulos se comprueban antes de comparar valores, incluido el clima opcional.
    actual = actual[esperada.columns].sort_values(clave).reset_index(drop=True)
    esperada = esperada.sort_values(clave).reset_index(drop=True)
    pd.testing.assert_frame_equal(actual.isna(), esperada.isna())
    pd.testing.assert_frame_equal(actual, esperada, check_dtype=False, check_exact=True)


@pytest.mark.parametrize("con_clima", [False, True], ids=["sin-clima", "con-clima-parcial"])
def test_ventas_diarias_cuentan_tickets_distintos_y_conservan_fechas(ventas, con_clima):
    esperada = pd.DataFrame(
        {
            "fecha": pd.to_datetime(["2025-01-31", "2025-02-02"]),
            "evento": ["", "cabalgata"],
            "tickets": [1, 2],
            "piezas": [3, 5],
            "venta": [40.0, 60.0],
            "ganancia": [17.0, 25.0],
            "venta_fiado": [0.0, 50.0],
            "dia_semana": ["Friday", "Sunday"],
        }
    )
    clima = pd.DataFrame()
    if con_clima:
        clima = pd.DataFrame(
            {
                "fecha": pd.to_datetime(["2025-01-31"]),
                "temp_max_c": [29.0],
                "lluvia_mm": [0.0],
            }
        )
        esperada = esperada.assign(temp_max_c=[29.0, None], lluvia_mm=[0.0, None])
    actual = oro(ventas, clima)["ventas_diarias"]
    comprobar_tabla(actual, esperada, ["fecha", "evento", *LINAJE])


def test_ventas_producto_mes_agrupan_y_suman_por_categoria(ventas):
    esperada = pd.DataFrame(
        {
            "mes": ["2025-01", "2025-01", "2025-02", "2025-02"],
            "producto": ["Arroz", "Leche", "Arroz", "Leche"],
            "categoria": ["basicos", "lacteos", "basicos", "lacteos"],
            "piezas": [2, 1, 4, 1],
            "venta": [20.0, 20.0, 40.0, 20.0],
            "ganancia": [8.0, 9.0, 16.0, 9.0],
        }
    )
    actual = oro(ventas, pd.DataFrame())["ventas_producto_mes"]
    comprobar_tabla(actual, esperada, ["mes", "producto", "categoria", *LINAJE])


def test_fiados_por_cliente_excluyen_contado_y_cuadran_con_ventas_diarias(ventas):
    tablas = oro(ventas, pd.DataFrame())
    esperada = pd.DataFrame({"cliente_fiado": ["F001"], "compras": [1], "adeudo_bruto": [50.0]})
    fiados = tablas["fiados_por_cliente"]
    comprobar_tabla(fiados, esperada, ["cliente_fiado", *LINAJE])
    assert fiados["adeudo_bruto"].sum() == tablas["ventas_diarias"]["venta_fiado"].sum()


def test_margen_por_producto_reconcilia_importes_y_tickets(ventas):
    esperada = pd.DataFrame({
        "producto": ["Arroz", "Leche"], "categoria": ["basicos", "lacteos"],
        "piezas": [6, 2], "tickets": [3, 2], "venta": [60.0, 40.0],
        "ganancia": [24.0, 18.0], "margen_pct": [40.0, 45.0],
    })
    actual = oro(ventas, pd.DataFrame())["margen_por_producto"]
    comprobar_tabla(actual, esperada, ["producto", "categoria", *LINAJE])


def test_ventas_por_evento_usan_el_promedio_diario(ventas):
    # Un segundo día de cabalgata con una venta de 10 y ganancia de 4.
    adicional = ventas.iloc[[-1]].assign(
        fecha=pd.Timestamp("2025-02-09"), ticket="T0000004",
    )
    ventas = pd.concat([ventas, adicional], ignore_index=True)
    esperada = pd.DataFrame({
        "evento": ["", "cabalgata"], "dias": [1, 2], "venta_total": [40.0, 70.0],
        "venta_promedio_dia": [40.0, 35.0], "ganancia_total": [17.0, 29.0],
    })
    actual = oro(ventas, pd.DataFrame())["ventas_por_evento"]
    comprobar_tabla(actual, esperada, ["evento", *LINAJE])


def test_ventas_por_dia_semana_promedian_domingo_por_fecha(ventas):
    adicional = ventas.iloc[[-1]].assign(
        fecha=pd.Timestamp("2025-02-09"), ticket="T0000004",
    )
    ventas = pd.concat([ventas, adicional], ignore_index=True)
    esperada = pd.DataFrame({
        "dia_semana": ["Friday", "Sunday"], "dias": [1, 2],
        "venta_promedio": [40.0, 35.0], "ganancia_promedio": [17.0, 14.5],
    })
    actual = oro(ventas, pd.DataFrame())["ventas_por_dia_semana"]
    comprobar_tabla(actual, esperada, ["dia_semana", *LINAJE])


def test_competencia_filtra_el_radio_y_la_tienda_piloto():
    from pipeline.geo import competencia

    tiendas = pd.DataFrame({
        "osm_id": ["node/1", "node/2", "node/3"],
        "nombre": ["Tienda cercana", "Tienda lejana", "El Amiguito"],
        "giro": ["convenience"] * 3,
        "lat": [19.2675, 19.28, 19.2675],
        "lon": [-103.7375] * 3,
    }).assign(**(LINAJE | {"fuente": "osm_overpass"}))
    piloto = {
        "nombre": "El Amiguito", "lat": 19.2675, "lon": -103.7375,
        "coordenadas_confirmadas": False,
    }
    actual = competencia(tiendas, piloto=piloto, radio_m=500)
    esperada = tiendas.iloc[[0]].assign(
        distancia_m=0.0, radio_m=500, tienda_piloto="El Amiguito",
        coordenadas_piloto_confirmadas=False,
    )
    pd.testing.assert_frame_equal(actual[esperada.columns], esperada)
    assert set(actual.columns) == set(esperada.columns)
