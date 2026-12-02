"""La demo del Demo Day manda a cuarentena exactamente los 3 tickets malos, con su motivo."""

import pandas as pd

from demo.caja_del_dia import MALOS, historial, lote_del_dia
from pipeline.ejecutar import ESQUEMA_VENTAS, validar


def test_lote_del_dia_manda_los_malos_a_cuarentena():
    previo = historial()
    lote = lote_del_dia(previo, semilla=7).assign(
        archivo_bronce="caja.csv.gz", capturado_utc="2026-12-02T10:00:00+00:00")
    lote[["cliente_fiado", "evento"]] = lote[["cliente_fiado", "evento"]].fillna("")
    lote["fecha"] = pd.to_datetime(lote["fecha"])
    buenos, malos = validar(lote, ESQUEMA_VENTAS)
    assert len(malos) == len(MALOS)
    for esperado in (m["motivo_esperado"] for m in MALOS):
        assert malos["motivo"].str.contains(esperado).any(), esperado
    assert lote["ticket"].is_unique
    assert lote["ticket"].min() > previo["ticket"].max()
    assert lote["fecha"].nunique() == 1
