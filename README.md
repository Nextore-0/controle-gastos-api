# Controle de Gastos — API + Dashboard

Projeto em Python para aprender, na prática, as ferramentas que programadores usam no dia a dia: **FastAPI, SQLite, pytest, Git e ambiente virtual**.

A ideia é a mesma do seu controle de gastos: cadastrar despesas como `mercado 56` (R$ 56,00 no mercado), listar, somar por categoria e ver tudo num dashboard simples.

## O que você vai aprender

- Criar uma API REST com FastAPI (GET, POST, DELETE)
- Validar dados com Pydantic
- Salvar dados num banco SQLite
- Testar a API com pytest
- Servir um front-end simples que consome a API
- Versionar tudo com Git e GitHub

## Como rodar

```bash
# 1. Entrar na pasta do projeto
cd controle-gastos-api

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
# Windows:
# .venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Rodar a API
uvicorn app.main:app --reload

# 5. Abrir no navegador
# Dashboard: http://127.0.0.1:8000/
# Documentação automática da API: http://127.0.0.1:8000/docs
```

## Endpoints

| Método | Rota | O que faz |
| --- | --- | --- |
| `GET` | `/expenses` | Lista os gastos (aceita `?month=2026-12`) |
| `POST` | `/expenses` | Cria um gasto |
| `DELETE` | `/expenses/{id}` | Apaga um gasto |
| `GET` | `/expenses/summary` | Total e total por categoria (aceita `?month=2026-12`) |
| `GET` | `/` | Dashboard |

Exemplo de gasto (POST `/expenses`):

```json
{
  "description": "mercado",
  "category": "Mercado",
  "amount": 56.00,
  "date": "2026-12-10"
}
```

Categorias sugeridas: Moradia, Mercado, Alimentação, Transporte, Lazer, Assinaturas, Saúde, Compras, Contas, Outros.

## Testes

```bash
pytest -v
```

## Próximos passos sugeridos

1. ~~Testes com pytest~~ ✅
2. ~~Dashboard simples~~ ✅
3. ~~Filtro por mês~~ ✅, com seletor de mês no dashboard
4. ~~Gráfico no dashboard com os gastos por categoria~~ ✅, com barras proporcionais, valor e percentual do mês
5. Rodar os testes no GitHub Actions a cada push
6. Adicionar edição de gasto (`PUT /expenses/{id}`)
