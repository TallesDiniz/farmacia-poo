# Farmácia de Bairro — Sistema Completo em POO

Backend em **Python + FastAPI** para controle de estoque e registro de vendas de uma farmácia de bairro, desenvolvido na disciplina **Programação Orientada a Objetos** do curso de **Análise e Desenvolvimento de Sistemas (FATEC Mogi das Cruzes)**.

## Integrantes

- **Talles** — [@TallesDiniz](https://github.com/TallesDiniz)
- **João Pedro** — [@docarmojoao4](https://github.com/docarmojoao4)

## Quadro Kanban

- [Kanban — Farmácia POO](https://github.com/users/TallesDiniz/projects/4)

## Arquitetura em 4 camadas

```text
farmacia-poo/
├── app/
│   ├── data/           # persistência em arquivos *.json (sem banco de dados)
│   ├── models/         # domínio, regras de negócio e exceções próprias
│   ├── controllers/    # orquestração entre models e repositórios
│   ├── routes/         # endpoints FastAPI e schemas Pydantic
│   └── repositories/   # Repositorio (ABC) e RepositorioJson
├── tests/              # testes automatizados com pytest
├── main.py             # ponto de entrada FastAPI
├── requirements.txt
└── README.md
```

## Como instalar e executar

```bash
# 1. Criar e ativar o ambiente virtual
python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux / macOS:
source .venv/bin/activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Subir a API
uvicorn main:app --reload
```

Documentação interativa (Swagger): `http://127.0.0.1:8000/docs`

## Como rodar os testes

```bash
pytest
```

## Rotas da API

| Método | Rota | O que faz | Respostas |
| --- | --- | --- | --- |
| GET | `/produtos?tipo=` | lista produtos (filtro por categoria) | 200, 422 |
| GET | `/produtos/{id}` | busca produto | 200, 404 |
| POST | `/produtos` | cria produto | 201, 422 |
| PUT | `/produtos/{id}` | altera todos os campos editáveis | 200, 404, 422 |
| PATCH | `/produtos/{id}` | altera parcialmente (só os campos enviados) | 200, 404, 422 |
| DELETE | `/produtos/{id}` | remove produto (recusa se já vendido) | 204, 404, 409 |
| POST | `/vendas` | registra venda (valida estoque, validade e receita) | 201, 404, 409, 422 |
| GET | `/vendas/{id}` | busca venda | 200, 404 |
| GET | `/vendas/{id}/total` | total da venda com desconto polimórfico | 200, 404 |

Exemplo de `PATCH /produtos/1` (só o estoque muda):

```json
{ "estoque": 50 }
```

Os dados ficam em `app/data/produtos.json` e `app/data/vendas.json` e continuam lá após reiniciar o servidor.
