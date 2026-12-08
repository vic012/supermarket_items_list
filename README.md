# Lista de Supermercados 🛒

CRUD simples para criar, ler, atualizar e excluir listas de compras de supermercado.

## Tecnologias

- **Python 3** + **Flask**
- **SQLite** (arquivo `listas.db`, criado automaticamente)
- HTML/CSS com templates Jinja2

## Como rodar

```bash
cd lista_de_supermercados
python3 app.py
```

Depois abra: **http://127.0.0.1:5000**

> A aplicação já cria o banco `listas.db` na primeira execução.

## Testes

A suíte usa **pytest** e cobre banco de dados, filtros de template, todas as
rotas do CRUD, validações e segurança (escape de HTML e SQL injection).

```bash
pip install -r requirements-dev.txt
python3 -m pytest
```

Para ver a cobertura:

```bash
python3 -m pytest --cov=app --cov-report=term-missing
```

## Funcionalidades

| Ação | Rota |
| --- | --- |
| Listar listas | `GET /` |
| Criar lista | `GET/POST /nova` |
| Ver lista | `GET /lista/<id>` |
| Editar lista | `GET/POST /editar/<id>` |
| Excluir lista | `POST /excluir/<id>` |

Cada lista possui: **nome** (obrigatório), **mercado**, **data da compra**, **itens** (um por linha)
e **observações**.

## Estrutura

```
lista_de_supermercados/
├── app.py                  # Rotas e acesso ao banco
├── listas.db               # Banco SQLite (gerado automaticamente)
├── pytest.ini              # Configuração do pytest
├── requirements.txt        # Dependências da aplicação
├── requirements-dev.txt    # Dependências de desenvolvimento/testes
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── form.html
│   └── ver.html
├── static/
│   └── style.css
├── tests/
│   ├── conftest.py         # Fixtures (banco temporário e isolado)
│   ├── test_database.py
│   ├── test_filters.py
│   ├── test_index.py
│   ├── test_create.py
│   ├── test_view.py
│   ├── test_edit.py
│   ├── test_delete.py
│   └── test_security.py
└── README.md
```
