"""Testes da visualização de uma lista (GET /lista/<id>)."""


def test_ver_lista_existente_mostra_todos_os_dados(client, insert_lista):
    lista_id = insert_lista(
        nome="Compras",
        mercado="Central",
        data_compra="2026-12-08",
        itens="Arroz\nFeijão\nLeite",
        observacoes="Sem pressa",
        criado_em="2026-12-01T10:00:00",
        atualizado_em="2026-12-02T11:30:00",
    )

    resposta = client.get(f"/lista/{lista_id}")
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "Compras" in html
    assert "🏪 Central" in html
    assert "08/12/2026" in html
    assert "Itens (3)" in html
    for item in ("Arroz", "Feijão", "Leite"):
        assert item in html
    assert html.count('type="checkbox"') == 3
    assert "Sem pressa" in html
    assert "01/12/2026" in html
    assert "02/12/2026" in html


def test_ver_lista_sem_dados_opcionais(client, insert_lista):
    lista_id = insert_lista(
        nome="Vazia",
        mercado="",
        data_compra="",
        itens="",
        observacoes="",
    )

    html = client.get(f"/lista/{lista_id}").get_data(as_text=True)

    assert "Sem data" in html
    assert "Nenhum item nesta lista." in html
    assert "Sem observações." in html
    assert "Itens (0)" in html
    assert "🏪" not in html
    assert html.count('type="checkbox"') == 0


def test_ver_lista_inexistente_redireciona_com_aviso(client):
    resposta = client.get("/lista/999")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"

    html = client.get("/lista/999", follow_redirects=True).get_data(as_text=True)
    assert "Lista não encontrada." in html


def test_ver_id_nao_inteiro_retorna_404(client):
    assert client.get("/lista/abc").status_code == 404
