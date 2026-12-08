"""Testes da exclusão de listas (POST /excluir/<id>)."""


def test_post_excluir_remove_lista_e_redireciona(client, db, insert_lista):
    lista_id = insert_lista(nome="Para excluir")

    resposta = client.post(f"/excluir/{lista_id}")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"

    total = db.execute(
        "SELECT COUNT(*) FROM listas WHERE id = ?", (lista_id,)
    ).fetchone()[0]
    assert total == 0


def test_post_excluir_mostra_mensagem_de_sucesso(client, insert_lista):
    lista_id = insert_lista(nome="Para excluir")

    resposta = client.post(f"/excluir/{lista_id}", follow_redirects=True)
    html = resposta.get_data(as_text=True)

    assert resposta.status_code == 200
    assert "aviso-sucesso" in html
    assert "Lista &#34;Para excluir&#34; excluída." in html


def test_post_excluir_remove_apenas_a_lista_alvo(client, db, insert_lista):
    lista_id = insert_lista(nome="Alvo")
    outra_id = insert_lista(nome="Preservada")

    client.post(f"/excluir/{lista_id}")

    restantes = [
        linha["id"] for linha in db.execute("SELECT id FROM listas").fetchall()
    ]
    assert restantes == [outra_id]


def test_post_excluir_lista_inexistente_redireciona_com_aviso(client):
    resposta = client.post("/excluir/999")

    assert resposta.status_code == 302
    assert resposta.headers["Location"] == "/"

    html = client.post("/excluir/999", follow_redirects=True).get_data(as_text=True)
    assert "Lista não encontrada." in html


def test_get_excluir_nao_e_permitido(client, db, insert_lista):
    lista_id = insert_lista()

    resposta = client.get(f"/excluir/{lista_id}")

    assert resposta.status_code == 405
    assert db.execute("SELECT COUNT(*) FROM listas").fetchone()[0] == 1


def test_excluir_id_nao_inteiro_retorna_404(client):
    assert client.post("/excluir/abc").status_code == 404
