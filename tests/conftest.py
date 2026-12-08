"""Fixtures compartilhadas pelos testes da aplicação."""

import sqlite3
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

import app as app_module  # noqa: E402


@pytest.fixture
def flask_app(tmp_path, monkeypatch):
    """Uma instância da aplicação usando um banco temporário e isolado."""
    monkeypatch.setattr(app_module, "DATABASE", str(tmp_path / "listas_teste.db"))
    app_module.init_db()
    app_module.app.config.update(
        TESTING=True,
        SECRET_KEY="chave-de-teste",
    )
    return app_module.app


@pytest.fixture
def client(flask_app):
    """Cliente HTTP de testes do Flask."""
    return flask_app.test_client()


@pytest.fixture
def db(flask_app):
    """Conexão direta com o banco temporário, para inspeções e preparação."""
    conexao = sqlite3.connect(app_module.DATABASE)
    conexao.row_factory = sqlite3.Row
    try:
        yield conexao
    finally:
        conexao.close()


@pytest.fixture
def insert_lista(db):
    """Insere uma lista diretamente no banco e devolve o id criado."""

    def _insert(**campos):
        dados = {
            "nome": "Lista de teste",
            "mercado": "Mercado Central",
            "data_compra": "2026-12-08",
            "itens": "Arroz\nFeijão",
            "observacoes": "",
            "criado_em": "2026-12-01T10:00:00",
            "atualizado_em": "2026-12-01T10:00:00",
        }
        dados.update(campos)
        cursor = db.execute(
            """
            INSERT INTO listas
                (nome, mercado, data_compra, itens, observacoes,
                 criado_em, atualizado_em)
            VALUES (:nome, :mercado, :data_compra, :itens, :observacoes,
                    :criado_em, :atualizado_em)
            """,
            dados,
        )
        db.commit()
        return cursor.lastrowid

    return _insert


@pytest.fixture
def criar_lista(client):
    """Envia um POST para /nova, permitindo sobrescrever os campos padrão."""

    def _criar(**campos):
        seguir_redirecionamento = campos.pop("follow_redirects", False)
        dados = {
            "nome": "Compras da semana",
            "mercado": "Supermercado Central",
            "data_compra": "2026-12-08",
            "itens": "Arroz\nFeijão\nLeite",
            "observacoes": "Comprar no atacado",
        }
        dados.update(campos)
        return client.post(
            "/nova", data=dados, follow_redirects=seguir_redirecionamento
        )

    return _criar
