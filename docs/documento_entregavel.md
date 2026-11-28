# Sistema Completo em POO — Farmácia de Bairro

> **Versão oficial no Google Docs:** [Sistema Completo em POO — Farmácia de Bairro](https://docs.google.com/document/d/1v4zy9qS1klGZMCaiJmip9zWuLFlChkiHAzmfLZz04to/edit)

**Instituição:** Faculdade de Tecnologia de Mogi das Cruzes (FATEC Mogi das Cruzes)

**Curso:** Tecnologia em Análise e Desenvolvimento de Sistemas (ADS)

**Disciplina:** Programação Orientada a Objetos (POO)

**Professor:** [A preencher]

**Turma / Semestre:** [A preencher]

**Autores:** Talles Miguel dos Santos Diniz e João Pedro do Carmo

**Mogi das Cruzes — SP**

---

## Identificação da Equipe

| Nome no SIGA | Usuário GitHub | Conta Google |
| --- | --- | --- |
| Talles Miguel dos Santos Diniz | TallesDiniz | tallessdiniz@gmail.com |
| João Pedro do Carmo | docarmojoao4 | [A preencher] |

- **Repositório GitHub:** [https://github.com/TallesDiniz/farmacia-poo](https://github.com/TallesDiniz/farmacia-poo)
- **Quadro Kanban:** [https://github.com/users/TallesDiniz/projects/4](https://github.com/users/TallesDiniz/projects/4)

---

## 1. Introdução

### 1.1 Tema

O presente projeto consiste no desenvolvimento, do zero, do backend completo de um sistema para gestão de uma **Farmácia de Bairro**, implementado em **Python** com **FastAPI**, aplicando os pilares de Programação Orientada a Objetos (abstração, herança, polimorfismo, encapsulamento e composição) em uma arquitetura em quatro camadas com persistência em arquivos JSON (sem banco de dados).

### 1.2 Usuários do sistema

- **Balconistas e farmacêuticos:** responsáveis pelo cadastro e manutenção do catálogo de produtos, conferência de validade e receita médica, registro de vendas e acompanhamento de saldo em estoque.
- **Gerente da farmácia:** acompanha o catálogo, o histórico de vendas e o valor total apurado nas vendas realizadas.

### 1.3 Problema resolvido

Em farmácias de bairro que operam sem um sistema estruturado, são comuns falhas operacionais críticas: venda de itens acima da quantidade disponível em estoque (gerando saldo negativo), dispensação de medicamentos controlados sem registro do número de receita, comercialização de produtos vencidos e aplicação inconsistente de descontos entre categorias.

O sistema resolve esses problemas centralizando todas as regras de negócio na camada de domínio (`app/models/`), impedindo estados inválidos por meio de exceções próprias traduzidas para códigos HTTP adequados, garantindo persistência em disco via arquivos JSON e validando cada regra com testes automatizados em `pytest`.

---

## 2. Regras de Negócio

Todas as regras abaixo vivem na camada de domínio (`app/models/`) — ou, quando envolvem checagem entre agregados persistidos (como RN06), na orquestração da camada de aplicação (`app/controllers/`) — nunca na camada de rotas (`app/routes/`). Todos os valores monetários e percentuais de desconto utilizam o tipo `Decimal` para evitar erros de arredondamento de ponto flutuante.

| Código | Regra de Negócio | Onde vive | Exceção / HTTP |
| --- | --- | --- | --- |
| **RN01** | Medicamento **controlado** só pode ser vendido quando o **número de receita** for informado e não vazio (após remoção de espaços). | `app/models/` | `DadoInvalido` (422) |
| **RN02** | **Estoque nunca negativo:** nenhuma venda pode solicitar quantidade superior ao saldo disponível do produto, e o estoque jamais pode ficar menor que zero. | `app/models/` | `Conflito` (409) |
| **RN03** | **Desconto polimórfico por categoria:** cada subclasse de `Produto` define sua constante de desconto (`Medicamento`: 10%, `Controlado`: 5%, `Higiene`: 7%). O cálculo é polimórfico, sem uso de `if` ou `isinstance` sobre o tipo do produto em controllers ou rotas. | `app/models/` | — |
| **RN04** | **Total da venda e agrupamento:** o total da venda é a soma de `(preço unitário × quantidade)` já com o desconto polimórfico de cada produto. Itens repetidos do mesmo produto na mesma venda são agrupados (suas quantidades são somadas). | `app/models/` (`Venda`) | — |
| **RN05** | **Bloqueio de produto vencido:** todo produto possui data de `validade` (`date`, formato ISO `YYYY-MM-DD`). Produtos com validade anterior à data atual têm o **cadastro** bloqueado (`DadoInvalido` / 422) e a **venda** bloqueada (`Conflito` / 409). | `app/models/` | `DadoInvalido` (422) no cadastro; `Conflito` (409) na venda |
| **RN06** | **Integridade na exclusão:** não é permitido excluir (`DELETE /produtos/{id}`) um produto que já esteja registrado em alguma venda existente. | `app/controllers/` | `Conflito` (409) |

### 2.1 Valores escolhidos e justificativas (RN03)

Os percentuais de desconto são definidos como constantes de classe em `Decimal` nas respectivas subclasses de `Produto`:

- **`Medicamento` — `DESCONTO_MEDICAMENTO = Decimal("0.10")` (10%):** É o carro-chefe da farmácia de bairro, categoria em que o consumidor compara diretamente preços com grandes redes. Um desconto padrão de 10% torna o preço competitivo e favorece a fidelização de moradores da região em compras recorrentes.
- **`Controlado` — `DESCONTO_CONTROLADO = Decimal("0.05")` (5%):** Medicamentos controlados exigem maior rigor operacional (conferência e retenção de receita, armazenagem específica e escrituração) e possuem margem mais regulada. O desconto reduzido de 5% oferece benefício ao cliente sem comprometer a margem nem o custo operacional da dispensação controlada.
- **`Higiene` — `DESCONTO_HIGIENE = Decimal("0.07")` (7%):** Produtos de higiene pessoal possuem margem intermediária e atuam como itens complementares no balcão. O desconto de 7% estimula o giro de estoque e o aumento do ticket médio sem igualar ao desconto principal dos medicamentos.

### 2.2 Decisões complementares do domínio

- **Atributos comuns de `Produto`:** `id` (`int` sequencial), `nome`, `preco` (`Decimal`), `estoque` (`int`), `fabricante` (`str`) e `validade` (`date`).
- **Hierarquia de classes:** `Produto (ABC)` é a classe abstrata base; `Medicamento` herda de `Produto`; `Controlado` herda de `Medicamento` (sobrescrevendo o desconto para 5%, a categoria e a exigência de receita); `Higiene` herda de `Produto`.

---

## 3. Diagrama de Classes

![Diagrama de Classes UML — Farmácia de Bairro](./diagrama_classes.png)

O diagrama acima apresenta a estrutura orientada a objetos do sistema da Farmácia de Bairro organizada em três blocos principais. No núcleo do domínio, `Produto` é uma classe abstrata (`ABC`) que encapsula os atributos comuns (`_id`, `_nome`, `_preco`, `_estoque`, `_fabricante` e `_validade`) e define o contrato polimórfico por meio dos métodos abstratos `desconto()` e `categoria()`, além de comportamentos compartilhados como `preco_com_desconto()`, `exige_receita()`, `esta_vencido()` e `baixar_estoque()`. Dela herdam diretamente `Medicamento` (com `DESCONTO_MEDICAMENTO = 0.10`) e `Higiene` (com `DESCONTO_HIGIENE = 0.07`); `Controlado` herda de `Medicamento`, sobrescrevendo o desconto para `DESCONTO_CONTROLADO = 0.05`, a categoria e exigindo receita (`exige_receita()` retorna `True`). Para o registro comercial, `Venda` compõe um ou mais objetos `ItemVenda` (relação de composição `1` para `1..*`), e cada `ItemVenda` referencia um `Produto`, congelando o preço unitário no momento da venda e delegando o cálculo do total com desconto polimórfico e agrupamento de itens repetidos ao método `Venda.total()`. Na camada de persistência, `Repositorio` define a interface abstrata de acesso a dados implementada por `RepositorioJson`, que persiste os registros em arquivos JSON sem banco de dados. Por fim, a hierarquia de exceções próprias deriva de `ErroDeNegocio`, especializando-se em `DadoInvalido` (HTTP 422), `NaoEncontrado` (HTTP 404) e `Conflito` (HTTP 409) para separar as validações de negócio da tradução HTTP na camada de rotas.

*(Código-fonte do diagrama em Mermaid disponível em [diagrama_classes.mmd](./diagrama_classes.mmd).)*

---

## 4. Decisões de POO

*[A preencher na E2/E3: explicar classe abstrata, polimorfismo, encapsulamento e composição, acompanhados de trechos de código em texto.]*

---

## 5. Arquitetura em Camadas

*[A preencher na E3: detalhar o fluxo completo da requisição HTTP passando por `routes/` → `controllers/` → `models/` → `repositories/` → `app/data/*.json` e o retorno da resposta.]*

---

## 6. Tabela de Rotas

*[A preencher na E3: listar todas as rotas com método, caminho, descrição, códigos HTTP e exemplos de JSON de entrada e saída.]*

---

## 7. Tabela de Erros

*[A preencher na E2/E3: mapear `DadoInvalido` (422), `NaoEncontrado` (404), `Conflito` (409) e cenários que disparam cada exceção.]*

---

## 8. Testes

*[A preencher na E2/E3: listar os testes automatizados, a regra de negócio coberta por cada um e a saída completa do `pytest` em texto.]*

---

## 9. Organização da Equipe

O projeto é desenvolvido por dois integrantes, com tarefas divididas no quadro Kanban do GitHub ([Kanban — Farmácia POO](https://github.com/users/TallesDiniz/projects/4)) em quatro colunas (`A fazer`, `Em andamento`, `Em revisão`, `Concluído`):

| Etapa | Atividades principais | Responsável |
| --- | --- | --- |
| **E1 · Modelo** | Setup do repositório, `.gitignore`, `requirements.txt`, estrutura `app/` e `README.md` | Talles (`TallesDiniz`) |
| **E1 · Modelo** | Criação do documento oficial no Google Docs (capa, identificação, introdução, RN01–RN06) | João Pedro (`docarmojoao4`) / Talles (`TallesDiniz`) |
| **E1 · Modelo** | Diagrama de classes UML e parágrafo explicativo | Talles e João Pedro |
| **E2 · Regras** | `excecoes.py` e hierarquia `Produto`, `Medicamento`, `Controlado`, `Higiene` | Talles (`TallesDiniz`) |
| **E2 · Regras** | `ItemVenda`, `Venda` (composição, agrupamento, RN01–RN05) | João Pedro (`docarmojoao4`) |
| **E2 · Regras** | Testes unitários do domínio (`pytest`) | Talles e João Pedro |
| **E3 · API** | `repositories/` (`Repositorio` ABC + `RepositorioJson`), `routes/` e `main.py` | Talles (`TallesDiniz`) |
| **E3 · API** | `controllers/` de Produto e Venda + testes de integração da API e persistência | João Pedro (`docarmojoao4`) |
| **E3 · Docs e Final** | Consolidação do documento, validação em clone limpo e apresentação | Talles e João Pedro |

---

## 10. Uso de IA

Em conformidade com as diretrizes da disciplina, registramos de forma transparente como ferramentas de Inteligência Artificial (Antigravity / Google DeepMind) foram utilizadas no projeto:

| Etapa | Onde a IA foi usada | Para quê | O que foi decidido / alterado pelo grupo |
| --- | --- | --- | --- |
| **E1 · Planejamento e Setup** | Definição inicial de requisitos, criação do repositório GitHub, quadro Kanban e estrutura inicial de pastas | Organizar pendências do projeto, sugerir justificativas para os descontos, configurar `.gitignore`, `requirements.txt`, `README.md` e issues do Kanban | O grupo definiu todos os valores de negócio (descontos 10%/5%/7%, uso de `Decimal`, atributos `fabricante` e `validade`, `id` sequencial, herança `Controlado` → `Medicamento`, agrupamento de itens, bloqueio de produto vencido e `409` ao excluir produto vendido) e revisou/aprovou cada etapa antes dos commits. |
| **E1 · Documentação e Diagrama** | Estruturação inicial do Google Docs e geração do diagrama de classes UML em Mermaid | Estruturar a capa, tabela de identificação, introdução, regras RN01–RN06 e renderizar o diagrama de classes UML | O grupo revisa o texto e o diagrama, completa os dados individuais de identificação e registra suas contribuições próprias no histórico do documento. |

*[Continuar atualizando esta tabela durante a E2 e a E3.]*

---

## 11. Conclusão e Referências

### 11.1 Conclusão

*[A preencher na E3 após a conclusão da API e dos testes.]*

### 11.2 Referências

- PYTHON SOFTWARE FOUNDATION. **Python 3 Documentation**. Disponível em: [https://docs.python.org/3/](https://docs.python.org/3/).
- TIANGOLO. **FastAPI Documentation**. Disponível em: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/).
- PYDANTIC. **Pydantic Documentation**. Disponível em: [https://docs.pydantic.dev/](https://docs.pydantic.dev/).
- ENCODE. **Uvicorn Documentation**. Disponível em: [https://www.uvicorn.org/](https://www.uvicorn.org/).
- PYTEST. **pytest Documentation**. Disponível em: [https://docs.pytest.org/](https://docs.pytest.org/).
