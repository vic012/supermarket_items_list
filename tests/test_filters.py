"""Testes dos filtros de template."""

import pytest


@pytest.mark.parametrize(
    ("valor", "esperado"),
    [
        ("2026-12-08", "08/12/2026"),
        ("2000-01-01", "01/01/2000"),
        ("", "Sem data"),
        (None, "Sem data"),
        ("08/12/2026", "08/12/2026"),
        ("data-invalida", "data-invalida"),
    ],
)
def test_filtro_data_br(flask_app, valor, esperado):
    filtro = flask_app.jinja_env.filters["data_br"]

    assert filtro(valor) == esperado
