"""Testes da camada de banco de dados e dos helpers de conversão."""

import app as app_module

COLUNAS_ESPERADAS = {
    "id",
    "nome",
    "mercado",
    "data_compra",
    "itens",
    "observacoes",
    "criado_em",
    "atualizado_em",
}


def test_init_db_cria_tabela_com_todas_as_colunas(flask_app, db):
    colunas = {linha["name"] for linha in db.execute("PRAGMA table_info(listas)")}

    assert COLUNAS_ESPERADAS <= colunas


def test_init_db_pode_ser_executado_mais_de_uma_vez(flask_app, db):
    app_module.init_db()
    app_module.init_db()

    total = db.execute("SELECT COUNT(*) FROM listas").fetchone()[0]
    assert total == 0


def test_get_db_reutiliza_a_mesma_conexao_no_contexto(flask_app):
    with flask_app.app_context():
        assert app_module.get_db() is app_module.get_db()


def test_linha_para_lista_quebra_itens_e_remove_linhas_vazias(db, insert_lista):
    lista_id = insert_lista(itens="  Arroz \n\n Feijão  \n   \nLeite")

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    lista = app_module.linha_para_lista(linha)

    assert lista["itens"] == ["Arroz", "Feijão", "Leite"]
    assert lista["total_itens"] == 3
    assert lista["id"] == lista_id
    assert lista["nome"] == "Lista de teste"


def test_linha_para_lista_com_itens_vazios(db, insert_lista):
    lista_id = insert_lista(itens="")

    linha = db.execute("SELECT * FROM listas WHERE id = ?", (lista_id,)).fetchone()
    lista = app_module.linha_para_lista(linha)

    assert lista["itens"] == []
    assert lista["total_itens"] == 0


def test_buscar_lista_existente(flask_app, insert_lista):
    lista_id = insert_lista(nome="Encontrada")

    with flask_app.app_context():
        lista = app_module.buscar_lista(lista_id)

    assert lista is not None
    assert lista["nome"] == "Encontrada"


def test_buscar_lista_inexistente(flask_app):
    with flask_app.app_context():
        assert app_module.buscar_lista(9999) is None
