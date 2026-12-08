"""Testes da edição de listas (GET/POST /editar/<id>)."""

import pytest


def test_get_editar_preenche_formulario_com_os_dados_atuais(client, insert_lista):
    lista_id = insert_lista(
        nome="Original",
        mercado="Mercado X",
        data_compra="2026-12-08",
        itens="Arroz\nFeijão",
        observacoes="Observação original",
    )

    resposta = client.get(f"/editar/{lista_id}")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Editar lista" in html
    assert 'value="Original"' in html
    assert 'value="Mercado X"' in html
    assert 'value="2026-12-08"' in html
    assert "Arroz\nFeijão" in html
    assert "Observação original" in html
    assert f'action="/editar/{lista_id}"' in html
    assert "Salvar alterações" in html


def test_post_editar_atualiza_lista_e_redireciona(client, db, insert_lista):
    lista_id = insert_lista(
        nome="Original",
        mercado="Mercado X",
        data_compra="2026-12-01",
        itens="Arroz",
        observacoes="Antiga",
    )

    resposta = client.post(
        f"/editar/{lista_id}",
        data={
            "nome": "Atualizada",
            "mercado": "Mercado Y",
            "data_compra": "2026-12-08",
            "itens": "Arroz\nFeijão",
            "observacoes": "Nova",
        },
    )

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == f"/lista/{lista_id}"

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    assert linha["nome"] == "Atualizada"
    assert linha["mercado"] == "Mercado Y"
    assert linha["data_compra"] == "2026-12-08"
    assert linha["itens"] == "Arroz\nFeijão"
    assert linha["observacoes"] == "Nova"
    assert linha["criado_em"] == "2026-12-01T10:00:00"
    assert linha["atualizado_em"] != "2026-12-01T10:00:00"


def test_post_editar_mostra_mensagem_de_sucesso(client, insert_lista):
    lista_id = insert_lista(nome="Original")

    resposta = client.post(
        f"/editar/{lista_id}",
        data={"nome": "Atualizada"},
        follow_redirects=True,
    )
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "aviso-sucesso" in html
    assert "Lista &#34;Atualizada&#34; atualizada com sucesso!" in html


@pytest.mark.parametrize("nome", ["", "   ", None])
def test_post_editar_sem_nome_nao_atualiza_lista(client, db, insert_lista, nome):
    lista_id = insert_lista(nome="Original", mercado="Mercado X")
    dados = {"mercado": "Mercado Y"}
    if nome is not None:
        dados["nome"] = nome

    resposta = client.post(f"/editar/{lista_id}", data=dados)
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Informe um nome para a lista." in html
    assert "aviso-erro" in html

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    assert linha["nome"] == "Original"
    assert linha["mercado"] == "Mercado X"
    assert 'value="Mercado Y"' in html


def test_post_editar_permite_limpar_campos_opcionais(client, db, insert_lista):
    lista_id = insert_lista(
        nome="Original",
        mercado="Mercado X",
        data_compra="2026-12-08",
        itens="Arroz",
        observacoes="Observação",
    )

    client.post(f"/editar/{lista_id}", data={"nome": "Só nome"})

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    assert linha["nome"] == "Só nome"
    assert linha["mercado"] == ""
    assert linha["data_compra"] == ""
    assert linha["itens"] == ""
    assert linha["observacoes"] == ""


def test_post_editar_remove_espacos_das_bordas(client, db, insert_lista):
    lista_id = insert_lista()

    client.post(
        f"/editar/{lista_id}",
        data={
            "nome": "  Nome  ",
            "mercado": "  Mercado  ",
            "data_compra": " 2026-12-08 ",
            "itens": "  Arroz  ",
            "observacoes": "  Obs  ",
        },
    )

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    assert linha["nome"] == "Nome"
    assert linha["mercado"] == "Mercado"
    assert linha["data_compra"] == "2026-12-08"
    assert linha["itens"] == "Arroz"
    assert linha["observacoes"] == "Obs"


def test_get_editar_lista_inexistente_redireciona_com_aviso(client):
    resposta = client.get("/editar/999")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"

    html = client.get("/editar/999", follow_redirects=True).get_data(as_text=True)
    assert "Lista não encontrada." in html


def test_post_editar_lista_inexistente_nao_cria_nada(client, db):
    resposta = client.post("/editar/999", data={"nome": "Fantasma"})

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"
    assert db.execute("SELECT COUNT(*) FROM listas").fetchone()[0] == 0


def test_editar_id_nao_inteiro_retorna_404(client):
    assert client.get("/editar/abc").status_code == 404
