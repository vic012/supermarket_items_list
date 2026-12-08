import os
import secrets
import sqlite3
from datetime import datetime

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "listas.db")

app = Flask(__name__)
# A chave vem de variável de ambiente (nunca fica no repositório).
# Sem a variável, gera uma chave aleatória por execução — suficiente para uso local.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


# ---------------------------------------------------------------------------
# Banco de dados
# ---------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS listas (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                nome         TEXT NOT NULL,
                mercado      TEXT NOT NULL DEFAULT '',
                data_compra  TEXT NOT NULL DEFAULT '',
                itens        TEXT NOT NULL DEFAULT '',
                observacoes  TEXT NOT NULL DEFAULT '',
                criado_em    TEXT NOT NULL,
                atualizado_em TEXT NOT NULL
            )
            """
        )


def linha_para_lista(linha):
    """Converte uma linha do banco em um dicionário pronto para o template."""
    itens = [i.strip() for i in (linha["itens"] or "").splitlines() if i.strip()]
    return {
        "id": linha["id"],
        "nome": linha["nome"],
        "mercado": linha["mercado"],
        "data_compra": linha["data_compra"],
        "itens": itens,
        "total_itens": len(itens),
        "observacoes": linha["observacoes"],
        "criado_em": linha["criado_em"],
        "atualizado_em": linha["atualizado_em"],
    }


def buscar_lista(lista_id):
    linha = get_db().execute(
        "SELECT * FROM listas WHERE id = ?", (lista_id,)
    ).fetchone()
    return linha_para_lista(linha) if linha else None


# ---------------------------------------------------------------------------
# Filtros de template
# ---------------------------------------------------------------------------
@app.template_filter("data_br")
def data_br(valor):
    """'2026-12-08' -> '08/12/2026'."""
    if not valor:
        return "Sem data"
    try:
        return datetime.strptime(valor, "%Y-%m-%d").strftime("%d/%m/%Y")
    except ValueError:
        return valor


# ---------------------------------------------------------------------------
# Rotas (CRUD)
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    linhas = get_db().execute(
        "SELECT * FROM listas ORDER BY data_compra DESC, id DESC"
    ).fetchall()
    listas = [linha_para_lista(linha) for linha in linhas]
    total_itens = sum(lista["total_itens"] for lista in listas)
    return render_template(
        "index.html", listas=listas, total_itens=total_itens
    )


@app.route("/nova", methods=["GET", "POST"])
def nova():
    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        if not nome:
            flash("Informe um nome para a lista.", "erro")
            return render_template("form.html", lista=request.form, modo="nova")

        agora = datetime.now().isoformat(timespec="seconds")
        get_db().execute(
            """
            INSERT INTO listas
                (nome, mercado, data_compra, itens, observacoes,
                 criado_em, atualizado_em)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                nome,
                request.form.get("mercado", "").strip(),
                request.form.get("data_compra", "").strip(),
                request.form.get("itens", "").strip(),
                request.form.get("observacoes", "").strip(),
                agora,
                agora,
            ),
        )
        get_db().commit()
        flash(f'Lista "{nome}" criada com sucesso!', "sucesso")
        return redirect(url_for("index"))

    return render_template("form.html", lista=None, modo="nova")


@app.route("/lista/<int:lista_id>")
def ver(lista_id):
    lista = buscar_lista(lista_id)
    if lista is None:
        flash("Lista não encontrada.", "erro")
        return redirect(url_for("index"))
    return render_template("ver.html", lista=lista)


@app.route("/editar/<int:lista_id>", methods=["GET", "POST"])
def editar(lista_id):
    lista = buscar_lista(lista_id)
    if lista is None:
        flash("Lista não encontrada.", "erro")
        return redirect(url_for("index"))

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        if not nome:
            flash("Informe um nome para a lista.", "erro")
            return render_template(
                "form.html", lista=request.form, modo="editar", lista_id=lista_id
            )

        get_db().execute(
            """
            UPDATE listas
               SET nome = ?, mercado = ?, data_compra = ?, itens = ?,
                   observacoes = ?, atualizado_em = ?
             WHERE id = ?
            """,
            (
                nome,
                request.form.get("mercado", "").strip(),
                request.form.get("data_compra", "").strip(),
                request.form.get("itens", "").strip(),
                request.form.get("observacoes", "").strip(),
                datetime.now().isoformat(timespec="seconds"),
                lista_id,
            ),
        )
        get_db().commit()
        flash(f'Lista "{nome}" atualizada com sucesso!', "sucesso")
        return redirect(url_for("ver", lista_id=lista_id))

    return render_template(
        "form.html",
        lista={
            "nome": lista["nome"],
            "mercado": lista["mercado"],
            "data_compra": lista["data_compra"],
            "itens": "\n".join(lista["itens"]),
            "observacoes": lista["observacoes"],
        },
        modo="editar",
        lista_id=lista_id,
    )


@app.route("/excluir/<int:lista_id>", methods=["POST"])
def excluir(lista_id):
    lista = buscar_lista(lista_id)
    if lista is None:
        flash("Lista não encontrada.", "erro")
        return redirect(url_for("index"))

    get_db().execute("DELETE FROM listas WHERE id = ?", (lista_id,))
    get_db().commit()
    flash(f'Lista "{lista["nome"]}" excluída.', "sucesso")
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
