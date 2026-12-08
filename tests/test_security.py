"""Testes de segurança e de métodos HTTP."""

import pytest


def test_nome_e_itens_sao_escapados_no_html(client, db):
    nome = '<script>alert("xss")</script>'
    item = "<b>Arroz</b>"

    client.post("/nova", data={"nome": nome, "itens": item})
    lista_id = db.execute("SELECT id FROM listas").fetchone()["id"]

    html_index = client.get("/").get_data(as_text=True)
    html_lista = client.get(f"/lista/{lista_id}").get_data(as_text=True)

    for html in (html_index, html_lista):
        assert "&lt;script&gt;" in html
        assert "<script>alert" not in html
    assert "&lt;b&gt;Arroz&lt;/b&gt;" in html_index


def test_nome_com_sql_nao_apaga_a_tabela(client, db):
    nome = "x'); DROP TABLE listas; --"

    client.post("/nova", data={"nome": nome})

    total = db.execute("SELECT COUNT(*) FROM listas").fetchone()[0]
    assert total == 1
    assert db.execute("SELECT nome FROM listas").fetchone()["nome"] == nome


@pytest.mark.parametrize("rota", ["/lista/abc", "/editar/abc", "/excluir/abc"])
def test_ids_nao_inteiros_retornam_404(client, rota):
    assert client.get(rota).status_code == 404


def test_nova_nao_aceita_metodos_de_escrita_diferentes_de_post(client):
    assert client.put("/nova").status_code == 405
    assert client.delete("/nova").status_code == 405
