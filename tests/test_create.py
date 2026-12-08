"""Testes da criação de listas (GET/POST /nova)."""

from datetime import datetime

import pytest


def test_get_nova_exibe_formulario_de_criacao(client):
    resposta = client.get("/nova")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Nova lista" in html
    assert 'action="/nova"' in html
    assert 'name="nome"' in html
    assert 'name="mercado"' in html
    assert 'name="data_compra"' in html
    assert 'name="itens"' in html
    assert 'name="observacoes"' in html


def test_post_nova_cria_lista_e_redireciona(client, db):
    resposta = client.post(
        "/nova",
        data={
            "nome": "Compras da semana",
            "mercado": "Supermercado Central",
            "data_compra": "2026-12-08",
            "itens": "Arroz\nFeijão\nLeite",
            "observacoes": "Comprar no atacado",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"

    linha = db.execute("SELECT * FROM listas").fetchone()
    assert linha["nome"] == "Compras da semana"
    assert linha["mercado"] == "Supermercado Central"
    assert linha["data_compra"] == "2026-12-08"
    assert linha["itens"] == "Arroz\nFeijão\nLeite"
    assert linha["observacoes"] == "Comprar no atacado"
    assert linha["criado_em"] == linha["atualizado_em"]
    assert datetime.fromisoformat(linha["criado_em"])


def test_post_nova_mostra_mensagem_de_sucesso(client, criar_lista):
    resposta = criar_lista(nome="Feira", follow_redirects=True)
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "aviso-sucesso" in html
    assert "Lista &#34;Feira&#34; criada com sucesso!" in html


def test_post_nova_grava_campos_opcionais_vazios_quando_omitidos(client, db):
    resposta = client.post("/nova", data={"nome": "Só o nome"})

    assert resposta.status_code == 302
    linha = db.execute("SELECT * FROM listas").fetchone()
    assert linha["mercado"] == ""
    assert linha["data_compra"] == ""
    assert linha["itens"] == ""
    assert linha["observacoes"] == ""


def test_post_nova_remove_espacos_das_bordas(client, db):
    client.post(
        "/nova",
        data={
            "nome": "  Compras  ",
            "mercado": "  Mercado X  ",
            "data_compra": " 2026-12-08 ",
            "itens": "  Arroz \n Feijão  ",
            "observacoes": "  Urgente  ",
        },
    )

    linha = db.execute("SELECT * FROM listas").fetchone()
    assert linha["nome"] == "Compras"
    assert linha["mercado"] == "Mercado X"
    assert linha["data_compra"] == "2026-12-08"
    assert linha["itens"] == "Arroz \n Feijão"
    assert linha["observacoes"] == "Urgente"


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_post_nova_sem_nome_nao_cria_lista(client, db, nome):
    dados = {"mercado": "Central", "itens": "Arroz"}
    if nome is not None:
        dados["nome"] = nome

    resposta = client.post("/nova", data=dados)
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Informe um nome para a lista." in html
    assert "aviso-erro" in html
    assert db.execute("SELECT COUNT(*) FROM listas").fetchone()[0] == 0


def test_post_nova_com_erro_preserva_os_dados_digitados(client):
    resposta = client.post(
        "/nova",
        data={"nome": "  ", "mercado": "Central", "itens": "Arroz"},
    )
    html = resposta.get_data(as_text=True)

    assert 'value="Central"' in html
    assert "Arroz" in html


def test_post_nova_aceita_caracteres_unicode(client, db):
    client.post(
        "/nova",
        data={"nome": "Açaí & Pão", "itens": "Açaí\nPão de queijo"},
    )

    linha = db.execute("SELECT * FROM listas").fetchone()
    assert linha["nome"] == "Açaí & Pão"
    assert linha["itens"] == "Açaí\nPão de queijo"
