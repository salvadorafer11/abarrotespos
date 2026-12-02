"""Comparación del oro común de 23db671 y bcd64a2 generado en copias aisladas."""

import os
from pathlib import Path

import pandas as pd
import pytest

from pipeline.ejecutar import oro


def comparar_por_clave(actual, referencia, *, clave, tolerancia=0):
    """Exige igualdad de esquema, claves, nulos y valores, sin depender del orden."""
    assert actual.columns.is_unique, "Columnas duplicadas en la salida"
    assert referencia.columns.is_unique, "Columnas duplicadas en la referencia"
    # Regresión = que cambie algo que ya existía. Una columna nueva (p. ej. el linaje del
    # clima que pidió la auditoría) no rompe a quien ya consumía la tabla.
    faltan = set(referencia.columns) - set(actual.columns)
    assert not faltan, f"Columnas que desaparecieron: {sorted(faltan)}"
    for nombre, tabla in (("salida", actual), ("referencia", referencia)):
        assert not tabla[clave].isna().any().any(), f"Clave nula en {nombre}"
        assert not tabla.duplicated(clave).any(), f"Clave duplicada en {nombre}"

    columnas = referencia.columns
    actual = actual.loc[:, columnas].sort_values(clave).reset_index(drop=True)
    referencia = referencia.sort_values(clave).reset_index(drop=True)
    pd.testing.assert_frame_equal(actual.isna(), referencia.isna(), obj="Máscara de nulos")
    if tolerancia:
        flotantes = referencia.select_dtypes(include="floating").columns
        pd.testing.assert_frame_equal(
            actual.drop(columns=flotantes), referencia.drop(columns=flotantes),
            check_exact=True, obj="Claves y valores no flotantes",
        )
        pd.testing.assert_frame_equal(
            actual[flotantes], referencia[flotantes], check_exact=False,
            rtol=0, atol=tolerancia, obj="Valores flotantes",
        )
    else:
        pd.testing.assert_frame_equal(actual, referencia, check_exact=True, obj="Tabla por clave")


TRAZA = ["fuente", "archivo_bronce", "capturado_utc"]


@pytest.mark.parametrize(
    ("tabla", "clave"),
    [
        ("ventas_diarias", ["fecha", "evento", *TRAZA]),
        ("ventas_producto_mes", ["mes", "producto", "categoria", *TRAZA]),
        ("fiados_por_cliente", ["cliente_fiado", *TRAZA]),
        ("competencia_tienda_piloto", ["osm_id", *TRAZA]),
    ],
)
def test_no_regresion_entre_revisiones(tabla, clave):
    antes = os.environ.get("E3_ORO_ANTES")
    despues = os.environ.get("E3_ORO_DESPUES")
    if antes is None and despues is None:
        pytest.skip("Comparativa aislada: configurar E3_ORO_ANTES y E3_ORO_DESPUES")
    assert antes and despues, "Se requieren las dos salidas aisladas de oro"
    assert Path(antes).resolve() != Path(despues).resolve(), "Se requieren dos directorios"

    def leer(directorio):
        # Los CSV comparten formato. Solo evento usa el vacío como valor de negocio.
        resultado = pd.read_csv(
            Path(directorio) / f"{tabla}.csv", keep_default_na=False, na_values=[""],
        )
        if "evento" in resultado:
            resultado["evento"] = resultado["evento"].fillna("")
        return resultado

    comparar_por_clave(leer(despues), leer(antes), clave=clave, tolerancia=1e-8)


def test_ventas_por_producto_preservan_la_referencia_sintetica():
    """Cálculo manual congelado para este caso, independiente de la salida actual."""
    linaje = {
        "fuente": "pos_demo",
        "archivo_bronce": "fixture.csv.gz",
        "capturado_utc": "2026-11-23T00:00:00+00:00",
    }
    ventas = pd.DataFrame(
        {
            "ticket": ["T0000001", "T0000001", "T0000002"],
            "fecha": pd.to_datetime(["2025-01-01", "2025-01-01", "2025-02-01"]),
            "evento": ["", "", ""],
            "producto": ["Arroz", "Leche", "Arroz"],
            "categoria": ["basicos", "lacteos", "basicos"],
            "piezas": [2, 1, 3],
            "precio_unitario": [10.0, 20.0, 10.0],
            "costo_unitario": [6.0, 11.0, 6.0],
            "forma_pago": ["contado", "contado", "fiado"],
            "cliente_fiado": ["", "", "F001"],
        }
    ).assign(**linaje)
    referencia = pd.DataFrame(
        {
            "mes": ["2025-01", "2025-01", "2025-02"],
            "producto": ["Arroz", "Leche", "Arroz"],
            "categoria": ["basicos", "lacteos", "basicos"],
            "piezas": [2, 1, 3],
            "venta": [20.0, 20.0, 30.0],
            "ganancia": [8.0, 9.0, 12.0],
        }
    ).assign(**linaje)
    # to_period(...).astype(str) produce object con pandas anterior a 3.
    referencia["mes"] = referencia["mes"].astype(str)
    actual = oro(ventas, pd.DataFrame())["ventas_producto_mes"]
    comparar_por_clave(actual, referencia, clave=["mes", "producto", "categoria", *linaje])


@pytest.fixture
def referencia():
    return pd.DataFrame(
        {
            "mes": ["2025-01", "2025-01"],
            "producto": ["Arroz", "Leche"],
            "piezas": [2, 1],
            "venta": [20.0, 30.0],
            "clima": [None, 25.0],
        }
    )


def test_comparador_acepta_columnas_nuevas(referencia):
    """Agregar una columna (como el linaje del clima, H4) no es una regresión."""
    comparar_por_clave(referencia.assign(clima_fuente="open_meteo"), referencia,
                       clave=["mes", "producto"])


def test_comparador_acepta_cambios_de_orden(referencia):
    actual = referencia.iloc[::-1, ::-1]
    comparar_por_clave(actual, referencia, clave=["mes", "producto"])


@pytest.mark.parametrize(
    ("alterar", "mensaje"),
    [
        (lambda t: t.assign(venta=[30.0, 20.0]), "Tabla por clave"),
        (lambda t: t.assign(piezas=t["piezas"].astype(float)), "dtype"),
        (lambda t: t.assign(clima=[25.0, None]), "Máscara de nulos"),
        (lambda t: t.assign(producto=["Avena", "Leche"]), "Tabla por clave"),
        (lambda t: t.assign(producto=["Arroz", "Arroz"]), "Clave duplicada"),
        (lambda t: t.assign(producto=[None, "Leche"]), "Clave nula"),
        (lambda t: t.iloc[:1], "Máscara de nulos"),
        (lambda t: t.drop(columns="venta"), "desaparecieron"),
    ],
    ids=["valor", "tipo", "nulo", "clave", "duplicado", "clave-nula", "fila", "columna"],
)
def test_comparador_rechaza_regresiones(referencia, alterar, mensaje):
    with pytest.raises(AssertionError, match=mensaje):
        comparar_por_clave(alterar(referencia), referencia, clave=["mes", "producto"])
