"""Testes da página inicial (listagem de listas)."""


def test_index_sem_listas_mostra_estado_vazio(client):
    resposta = client.get("/")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Você ainda não tem listas" in html
    assert "0 listas" in html
    assert "0 itens" in html


def test_index_mostra_dados_e_totais(client, insert_lista):
    insert_lista(
        nome="Semana",
        mercado="Central",
        data_compra="2026-12-08",
        itens="Arroz\nFeijão",
    )
    insert_lista(
        nome="Festa",
        mercado="Atacadão",
        data_compra="2026-12-01",
        itens="Refrigerante",
    )

    html = client.get("/").get_data(as_text=True)

    assert "Semana" in html
    assert "Festa" in html
    assert "2 listas" in html
    assert "3 itens" in html
    assert "🏪 Central" in html
    assert "🏪 Atacadão" in html
    assert "08/12/2026" in html


def test_index_ordena_por_data_decrescente_e_depois_por_id(client, insert_lista):
    insert_lista(nome="Lista A", data_compra="2026-01-01")
    insert_lista(nome="Lista B", data_compra="2026-12-01")
    insert_lista(nome="Lista C", data_compra="2026-12-01")

    html = client.get("/").get_data(as_text=True)

    assert html.index("Lista C") < html.index("Lista B") < html.index("Lista A")


def test_index_coloca_listas_sem_data_por_ultimo(client, insert_lista):
    insert_lista(nome="Lista com data", data_compra="2026-12-01")
    insert_lista(nome="Lista sem data", data_compra="")

    html = client.get("/").get_data(as_text=True)

    assert html.index("Lista com data") < html.index("Lista sem data")


def test_index_mostra_no_maximo_quatro_itens_e_resume_o_restante(client, insert_lista):
    itens = "\n".join(f"Item {numero}" for numero in range(1, 7))
    insert_lista(nome="Lista grande", itens=itens)

    html = client.get("/").get_data(as_text=True)

    for numero in range(1, 5):
        assert f"Item {numero}" in html
    assert "Item 5" not in html
    assert "Item 6" not in html
    assert "+ 2 item(ns)" in html


def test_index_mostra_mensagem_para_lista_sem_itens(client, insert_lista):
    insert_lista(nome="Lista vazia", itens="")

    html = client.get("/").get_data(as_text=True)

    assert "Nenhum item adicionado ainda." in html


def test_index_usa_singular_para_uma_lista_e_um_item(client, insert_lista):
    insert_lista(nome="Lista única", itens="Arroz")

    html = client.get("/").get_data(as_text=True)

    assert "1 lista" in html
    assert "1 item" in html
    assert "1 listas" not in html
    assert "1 itens" not in html


def test_index_omite_mercado_quando_vazio(client, insert_lista):
    insert_lista(nome="Sem mercado", mercado="", itens="")

    html = client.get("/").get_data(as_text=True)

    assert "🏪" not in html
