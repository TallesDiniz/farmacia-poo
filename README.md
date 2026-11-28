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
├── main.py             # ponto de entrada FastAPI (E3)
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

# 3. Subir a API (disponível a partir da E3)
uvicorn main:app --reload
```

Documentação interativa (Swagger): `http://127.0.0.1:8000/docs`

## Como rodar os testes

```bash
pytest
```
