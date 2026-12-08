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
├── app.py              # Rotas e acesso ao banco
├── listas.db           # Banco SQLite (gerado automaticamente)
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── form.html
│   └── ver.html
├── static/
│   └── style.css
└── README.md
```
