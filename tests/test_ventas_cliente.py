"""El cargador de ventas reales acepta la plantilla, rellena opcionales y anonimiza fiados."""

import pandas as pd
import pytest

from extractores.config import RAIZ
from extractores.ventas_cliente import leer, preparar
from pipeline.ejecutar import ESQUEMA_VENTAS, validar


def test_plantilla_pasa_la_puerta_de_calidad_sin_nombres():
    df, avisos = preparar(leer(RAIZ / "docs" / "cliente" / "plantilla_ventas.csv"))
    assert "Doña Lupe" not in set(df["cliente_fiado"])
    assert set(df["cliente_fiado"]) == {"", "F001"}
    assert any("anonimizados" in a for a in avisos)
    df = df.assign(fecha=pd.to_datetime(df["fecha"]), archivo_bronce="ventas.csv.gz",
                   capturado_utc="2026-12-02T00:00:00+00:00")
    buenos, malos = validar(df, ESQUEMA_VENTAS)
    assert len(buenos) == 3 and len(malos) == 0
    assert (buenos["fuente"] == "pos_cliente").all()


def test_columnas_con_otro_nombre_y_faltantes():
    crudo = pd.DataFrame({"Fecha": ["2026-12-02"], "Producto": ["Pan"], "Cantidad": [3],
                          "Precio": [5.0], "Costo": [3.5]})
    df, avisos = preparar(crudo)
    assert df.loc[0, "piezas"] == 3 and df.loc[0, "hora"] == 12
    assert df.loc[0, "forma_pago"] == "contado"
    with pytest.raises(SystemExit, match="costo_unitario"):
        preparar(crudo.drop(columns="Costo"))
