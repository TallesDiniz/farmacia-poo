# AGENTS.md — Guia de trabalho do projeto

> **Projeto:** Sistema completo em POO — tema **Farmácia de bairro**
> **Disciplina:** Análise e Desenvolvimento de Sistemas · Programação Orientada a Objetos
> **Instituição:** FATEC Mogi das Cruzes
> **Fonte oficial:** `Prova final · Sistema completo em POO.pdf` (documento do professor)

Este arquivo é o contrato de trabalho entre o agente de IA e a equipe. Ele resume o PDF oficial e define como o agente deve se comportar. **Em caso de divergência, o PDF prevalece.**

---

## 1. Regras de conduta do agente (obrigatórias)

1. **Idioma:** responder sempre em **português do Brasil** — explicações, planos, dúvidas, mensagens de commit e documentação.
2. **Nunca criar, alterar ou apagar código sem autorização explícita.** Antes de qualquer implementação:
   - apresentar o plano (arquivos, classes, métodos, impacto);
   - aguardar aprovação;
   - após implementar, aguardar **revisão** antes de considerar a tarefa concluída.
3. **Dúvida = pergunta.** Se houver qualquer ambiguidade de regra de negócio, nome, valor, estrutura ou escopo, **perguntar antes de agir**. Não presumir requisitos.
4. **Nunca inventar valores de negócio** (percentuais de desconto, limites, prazos). Valores são decisão do grupo, definidos como **constantes de classe** e justificados no documento.
5. **Escopo mínimo:** só criar o que foi pedido. Nada de dependências, arquivos ou "melhorias" extras sem aprovação.
6. **Transparência:** registrar no documento oficial (seção *Uso de IA*) onde a IA foi usada, para quê e o que foi alterado do que ela sugeriu. Esconder o uso de IA penaliza a nota.
7. **Commits** seguem a convenção da seção 9 e só são feitos após revisão do código.
8. **Nunca** executar `git push`, criar repositório remoto, abrir PR ou publicar nada sem pedido explícito.

---

## 2. Objetivo do sistema

Construir **do zero** o backend completo de uma farmácia de bairro, em **Python + FastAPI**, na arquitetura em quatro camadas do `kioferta-api`, evoluindo o nível da P1 com: classe abstrata, composição, exceções próprias, persistência em arquivo e testes das regras.

**Usuários:** balconistas/farmacêuticos que registram vendas e controlam o estoque de uma farmácia de bairro; o gerente acompanha o total das vendas.

**Problema que resolve:** controlar estoque sem deixar saldo negativo, impedir venda de medicamento controlado sem receita e aplicar descontos por categoria de forma consistente — sem banco de dados.

---

## 3. Estrutura de pastas obrigatória

```
farmacia-poo/
├── app/
│   ├── data/                 # arquivos *.json (persistência)
│   ├── models/               # classes do domínio + excecoes.py
│   ├── controllers/          # regras de aplicação: chamam models e repositório
│   ├── routes/               # FastAPI: recebem requisição e devolvem resposta
│   └── repositories/         # Repositorio (abstrato) e RepositorioJson
├── tests/                    # testes com pytest
├── docs/                     # documento entregável e diagrama de classes
├── main.py
├── requirements.txt
└── README.md
```

**Regras de camada (valem nota):**

| Camada | Pode | Não pode |
|---|---|---|
| `routes/` | validar formato (schemas Pydantic), traduzir exceção → HTTP | conter regra de negócio, acessar arquivo, calcular desconto/estoque |
| `controllers/` | orquestrar models + repositório, decidir fluxo da aplicação | calcular regra que pertence ao model, montar HTTPException |
| `models/` | regras de negócio, validações, cálculos | importar FastAPI, ler/escrever arquivo |
| `repositories/` | ler/escrever JSON, converter dict ↔ objeto | conter regra de negócio |

Qualquer regra de negócio dentro de `routes/` **zera o critério P6**.

---

## 4. Modelo de domínio (aprovado pelo grupo)

```
Produto (ABC)
├── Medicamento (DESCONTO_MEDICAMENTO = Decimal("0.10"))
│   └── Controlado (DESCONTO_CONTROLADO = Decimal("0.05"), exige receita)
└── Higiene (DESCONTO_HIGIENE = Decimal("0.07"))

ItemVenda (produto + quantidade + preço unitário no momento da venda)
Venda (compõe ItemVenda; agrupa itens repetidos; calcula total com desconto polimórfico)
```

- `Produto` é a classe abstrata do topo da hierarquia (herda de `ABC`), com `@abstractmethod` `desconto() -> Decimal` e `categoria() -> str`. Cada filha implementa do seu jeito e chama `super().__init__(...)`.
- Atributos comuns de `Produto`: `id` (`int` sequencial), `nome` (`str`), `preco` (`Decimal`), `estoque` (`int`), `fabricante` (`str`), `validade` (`date`).
- `Controlado` herda de `Medicamento`, sobrescrevendo `desconto()`, `categoria()` e `exige_receita() -> True`.
- `Venda` **compõe** `ItemVenda` (que referencia `Produto`): composição real, não herança. Itens repetidos do mesmo produto são agrupados.
- Valores monetários e percentuais usam `Decimal`.
- Exceções em `app/models/excecoes.py`: `ErroDeNegocio` (base) + `NaoEncontrado` (404), `Conflito` (409), `DadoInvalido` (422).

---

## 5. Regras de negócio do tema

| Código | Regra | Onde vive | Exceção |
|---|---|---|---|
| RN01 | Medicamento **controlado** só pode ser vendido com **número de receita** informado (string não vazia após `.strip()`) | `models` (validação) | `DadoInvalido` (422) |
| RN02 | **Estoque nunca negativo**: venda maior que o saldo é recusada; saldo não pode ficar < 0 | `models` | `Conflito` (409) |
| RN03 | **Desconto polimórfico por categoria** (`Decimal`): `Medicamento` 10%, `Controlado` 5%, `Higiene` 7%; o controller chama o mesmo método, sem `if`/`isinstance` | `models` (cada filha) | — |
| RN04 | Total da venda = soma de (preço unitário × quantidade) já com o desconto de cada produto, agrupando itens repetidos do mesmo produto | `models` (`Venda.total()`) | — |
| RN05 | **Produto vencido** (`validade < data atual`) tem cadastro bloqueado (`DadoInvalido` / 422) e venda bloqueada (`Conflito` / 409) | `models` | `DadoInvalido` (422) / `Conflito` (409) |
| RN06 | **Exclusão de produto já vendido** (`DELETE /produtos/{id}`) é recusada para preservar histórico | `controllers` | `Conflito` (409) |

Constantes de negócio (`DESCONTO_MEDICAMENTO = Decimal("0.10")`, `DESCONTO_CONTROLADO = Decimal("0.05")`, `DESCONTO_HIGIENE = Decimal("0.07")`) ficam **na classe**, com docstring justificando o valor.

Regras adicionais só entram com justificativa no documento.

---

## 6. API — rotas previstas (9 rotas)

| Método | Rota | O que faz | Respostas |
|---|---|---|---|
| GET | `/produtos?tipo=` | lista produtos, filtro opcional por categoria | 200 |
| GET | `/produtos/{id}` | busca por id | 200, 404 |
| POST | `/produtos` | cria produto | 201, 409, 422 |
| PUT | `/produtos/{id}` | altera produto (todos os campos editáveis) | 200, 404, 422 |
| PATCH | `/produtos/{id}` | altera produto parcialmente (só os campos enviados) | 200, 404, 422 |
| DELETE | `/produtos/{id}` | remove produto | 204, 404 |
| POST | `/vendas` | registra venda (valida estoque e receita) | 201, 404, 409, 422 |
| GET | `/vendas/{id}` | busca venda | 200, 404 |
| GET | `/vendas/{id}/total` | **rota de cálculo do tema**: total da venda | 200, 404 |

- Schemas Pydantic cuidam do **formato**; os models cuidam da **regra**.
- Toda exceção de negócio é traduzida para o HTTP correto. **Nenhuma regra de negócio pode terminar em 500.**
- Swagger (`/docs`) precisa permitir demonstrar: criar registro, provocar 404, provocar 409 e chamar a rota de cálculo.

---

## 7. Persistência

- `Repositorio` (abstrato) + `RepositorioJson` gravando em `app/data/*.json`.
- Os dados **continuam lá após reiniciar o servidor**.
- **Proibido** banco de dados. Usar apenas `json`/`pathlib` da biblioteca padrão.
- Escrita segura: carregar → validar → gravar arquivo inteiro (ou escrita atômica em arquivo temporário + `replace`).

---

## 8. Padrões de código

- **PEP 8**, nomes em `snake_case` para funções/variáveis e `PascalCase` para classes.
- **Type hints** em todas as assinaturas públicas; `from __future__ import annotations` quando necessário.
- **Docstrings** curtas em classes e métodos de regra.
- **Encapsulamento:** atributos protegidos (`_nome`), acesso por `@property`; setters validam e levantam `DadoInvalido` — nunca `ValueError` cru na borda.
- **Constantes de classe** em `UPPER_CASE`; sem números mágicos espalhados.
- **Sem `print`** no código de aplicação; logs pela `logging` se necessário.
- **Sem `if`/`isinstance` sobre o tipo de produto** em controllers/routes para decidir cálculo (critério P2).
- **Sem regra de negócio em `routes/`** (critério P6).
- Dependências permitidas: **FastAPI, Pydantic, Uvicorn, pytest** — e nada além disso.
- Código no documento entra como **texto em bloco de código**, nunca como print/imagem (a única imagem obrigatória é o diagrama de classes).

---

## 9. Git, commits e Kanban

- Um repositório por grupo, na organização do GitHub, com **Kanban** (tarefas divididas e cards concluídos).
- Branch principal: `main`. Trabalho em branches curtas: `feat/...`, `fix/...`, `docs/...`, `test/...`.
- **Conventional Commits**, tipo em inglês e descrição em português, no imperativo e no singular:

```
feat: adiciona classe abstrata Produto com desconto polimórfico
feat: implementa venda com validação de receita para controlados
fix: impede estoque negativo ao registrar venda
test: cobre RN02 com pytest
docs: atualiza tabela de rotas no documento
refactor: move cálculo do total para o model Venda
chore: configura requirements.txt
```

- Commits **pequenos e coesos** (um assunto por commit), com o corpo explicando o *porquê* quando não for óbvio.
- Nunca commitar `__pycache__/`, `.venv/`, arquivos temporários ou dados de teste sujos.
- O agente **propõe** a mensagem de commit e só executa depois da revisão.

---

## 10. Testes

- `pytest` na raiz do projeto (`pytest` deve rodar sem erro).
- Mínimo: **um teste por regra obrigatória do tema** (RN01, RN02, RN03/RN04) + **teste da classe abstrata** (instanciar `Produto` levanta `TypeError`).
- Testar também: 404, 409 e 422 pela API; persistência sobrevivendo a reinício (quando viável).
- Nomes de teste descritivos: `test_controlado_sem_receita_levanta_dado_invalido`.

---

## 11. Entregas e prazos (do PDF)

| Etapa | O que precisa existir |
|---|---|
| **E1 · Modelo** | tema sorteado/definido; Google Docs com capa e identificação; diagrama de classes; Kanban com tarefas divididas |
| **E2 · Regras** | `app/models` completa, com as regras do tema e **testes passando** |
| **E3 · API** | rotas, controllers, persistência JSON e documento completo |
| **Apresentação** | 12 min por grupo, demo no Swagger + `pytest` ao vivo; uma pergunta para cada integrante |

**Nota:** projeto 50 + documento 30 + apresentação 20. A nota individual usa o fator de participação (histórico do Docs, commits no GitHub e cards concluídos no Kanban).

**Antes de entregar:** clonar em pasta limpa, `pip install -r requirements.txt`, subir com `uvicorn main:app`, `pytest` passando, provar que a classe abstrata não instancia, garantir que não há `isinstance`/`if tipo ==` nos controllers e que os dados persistem após reiniciar.

**Penalidades:** não rodar com `pip install -r requirements.txt` + `uvicorn main:app` → P8 e P9 zerados; regra de negócio em `routes/` → P6 zerado; banco de dados → P7 zerado.

---

## 12. Documento oficial (Google Docs do grupo)

Estrutura obrigatória (padrão FATEC: capa, sumário automático, tópicos numerados, referências):

1. Introdução (tema, usuários, problema)
2. Regras de negócio numeradas (RN01, RN02…) com valores escolhidos e justificativa
3. Diagrama de classes (imagem + parágrafo lendo o diagrama)
4. Decisões de POO (classe abstrata, polimorfismo, encapsulamento, composição) **com trecho de código em texto**
5. Arquitetura em camadas (caminho da requisição até o JSON e de volta)
6. Tabela de rotas (método, caminho, o que faz, códigos, exemplo de JSON de entrada e saída)
7. Tabela de erros
8. Testes (lista, regra coberta, saída do pytest como texto)
9. Organização da equipe
10. Uso de IA (onde, para quê, o que foi alterado)
11. Conclusão e Referências (Python, FastAPI e o que mais foi consultado)

Cada integrante escreve **logado na própria conta**. Tabela de identificação (conta Google, usuário GitHub, nome no SIGA) logo após a capa. Não recriar nem copiar o documento — o histórico é avaliado.

---

## 13. Fluxo de trabalho do agente (passo a passo)

1. Ler o pedido e o PDF; se faltar informação, **perguntar**.
2. Apresentar plano curto: arquivos afetados, classes/métodos, regras cobertas, riscos.
3. **Aguardar aprovação.**
4. Implementar em passos pequenos, na camada correta.
5. Rodar `pytest` e, quando aplicável, subir a API para conferência.
6. Mostrar o diff/resumo e **aguardar revisão**.
7. Só então sugerir a mensagem de commit (e executar se autorizado).

### Definition of Done

- [ ] Regra implementada na camada certa, sem vazamento para `routes/`
- [ ] Tipagem, docstring e constante de classe quando aplicável
- [ ] Teste cobrindo a regra, passando
- [ ] Exceção própria traduzida para o HTTP correto
- [ ] Documento/Swagger atualizados quando o contrato mudar
- [ ] Revisão aprovada e commit no padrão

---

## 14. Decisões fechadas pelo grupo

1. **Descontos por categoria (RN03, em `Decimal`):** `Medicamento` = `10%`, `Controlado` = `5%`, `Higiene` = `7%` (justificativas registradas no documento).
2. **Atributos de `Produto` e `id`:** `id` (`int` sequencial), `nome`, `preco`, `estoque`, `fabricante` e `validade` (`date`, bloqueando cadastro e venda de vencidos — RN05).
3. **Hierarquia:** `Controlado` herda de `Medicamento` (sobrescreve desconto, categoria e exige receita).
4. **Validação da receita (RN01):** string não vazia após `.strip()`.
5. **Itens repetidos na venda (RN04):** agrupados (soma das quantidades do mesmo produto).
6. **Exclusão de produto já vendido (RN06):** bloqueada com `Conflito` (409).
7. **Endpoints:** `/produtos` e `/vendas` conforme seção 6, **incluindo `PATCH /produtos/{id}`** para alteração parcial (a categoria não é editável em `PUT`/`PATCH`).
8. **Equipe e links oficiais:**
   - **Integrantes:** Talles Miguel dos Santos Diniz (`TallesDiniz`) e João Pedro do Carmo (`docarmojoao4`)
   - **Repositório:** https://github.com/TallesDiniz/farmacia-poo
   - **Quadro Kanban:** https://github.com/users/TallesDiniz/projects/4
   - **Google Docs oficial:** https://docs.google.com/document/d/1v4zy9qS1klGZMCaiJmip9zWuLFlChkiHAzmfLZz04to/edit
