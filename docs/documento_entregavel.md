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

**Classe abstrata.** `Produto` herda de `ABC` e declara `desconto()` e `categoria()` como `@abstractmethod`; por isso `Produto(...)` levanta `TypeError`. As filhas implementam o contrato e chamam `super().__init__(...)`.

```python
class Produto(ABC):
    @abstractmethod
    def desconto(self) -> Decimal:
        """Retorna o percentual de desconto da categoria (RN03)."""

    def preco_com_desconto(self) -> Decimal:
        fator = Decimal("1") - self.desconto()
        return (self._preco * fator).quantize(CASAS_DECIMAIS, rounding=ROUND_HALF_UP)
```

**Polimorfismo.** O desconto é calculado chamando sempre `produto.preco_com_desconto()`; cada subclasse devolve a sua constante (`Medicamento` 10%, `Controlado` 5%, `Higiene` 7%). Nenhum controller ou rota usa `if`/`isinstance` sobre o tipo do produto. Para criar o objeto certo a partir do JSON usa-se um dicionário categoria → classe (`PRODUTOS_POR_CATEGORIA`).

```python
class Controlado(Medicamento):
    DESCONTO_CONTROLADO: Decimal = Decimal("0.05")

    def desconto(self) -> Decimal:
        return self.DESCONTO_CONTROLADO

    def exige_receita(self) -> bool:
        return True
```

**Encapsulamento.** Atributos protegidos (`_nome`, `_preco`, `_estoque`...) com `@property`; os setters validam e levantam `DadoInvalido` (nunca `ValueError` cru). A alteração via API (`PUT` e `PATCH`) passa por `Produto.atualizar_campos()`, que reaproveita os mesmos setters; assim a validação é idêntica à do cadastro.

```python
@estoque.setter
def estoque(self, valor: int) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int):
        raise DadoInvalido("O estoque deve ser um número inteiro.")
    if valor < 0:
        raise DadoInvalido("O estoque do produto não pode ser negativo.")
    self._estoque = valor
```

**Composição.** `Venda` compõe `ItemVenda` (a lista de itens nasce e morre com a venda) e cada item referencia um `Produto`. O item congela o preço unitário já com desconto no momento da venda, então mudar o preço depois não altera vendas antigas. Itens repetidos são agrupados em `adicionar_item`.

```python
def adicionar_item(self, produto: Produto, quantidade: int) -> None:
    existente = self._item_do_produto(produto)
    total_pedido = quantidade + (existente.quantidade if existente else 0)
    if total_pedido > produto.estoque:
        raise Conflito("Estoque insuficiente ...")
```

**PUT e PATCH.** `PUT` exige todos os campos editáveis (`nome`, `preco`, `estoque`, `fabricante`, `validade`); `PATCH` aceita qualquer subconjunto e altera só o que foi enviado (`model_dump(exclude_unset=True)`). Nos dois a categoria não pode ser alterada (campo extra gera 422) e a validade só é revalidada quando enviada.

---

## 5. Arquitetura em Camadas

Caminho de uma requisição `POST /vendas`:

1. **`routes/vendas.py`** recebe o JSON; o schema Pydantic valida só o formato e a rota chama o controller.
2. **`controllers/venda_controller.py`** carrega os produtos pelo repositório, monta a `Venda` e chama os métodos do model.
3. **`models/venda.py` e `models/produto.py`** aplicam RN01, RN02, RN04 e RN05 e levantam exceções próprias quando uma regra é violada.
4. **`repositories/repositorio_json.py`** grava em `app/data/produtos.json` e `app/data/vendas.json` usando arquivo temporário + `os.replace`.
5. A resposta volta pelo mesmo caminho. Se houve `ErroDeNegocio`, o handler de `routes/erros.py` o traduz para o `STATUS_HTTP` da exceção (404, 409 ou 422).

A venda é validada por inteiro antes de qualquer gravação: se um item falha, nenhum estoque é alterado.

---

## 6. Tabela de Rotas

| Método | Caminho | O que faz | Códigos |
| --- | --- | --- | --- |
| GET | `/produtos?tipo=` | lista produtos, filtro opcional por categoria | 200, 422 |
| GET | `/produtos/{id}` | busca produto | 200, 404 |
| POST | `/produtos` | cria produto | 201, 422 |
| PUT | `/produtos/{id}` | altera todos os campos editáveis | 200, 404, 422 |
| PATCH | `/produtos/{id}` | altera parcialmente (só os campos enviados) | 200, 404, 422 |
| DELETE | `/produtos/{id}` | remove produto (RN06) | 204, 404, 409 |
| POST | `/vendas` | registra venda | 201, 404, 409, 422 |
| GET | `/vendas/{id}` | busca venda | 200, 404 |
| GET | `/vendas/{id}/total` | rota de cálculo: total da venda | 200, 404 |

Exemplos de JSON:

`POST /produtos` (entrada)

```json
{"categoria": "medicamento", "nome": "Dipirona 500mg", "preco": "10.00", "estoque": 10, "fabricante": "Lab Saúde", "validade": "2027-12-31"}
```

`POST /produtos` (saída, 201)

```json
{"id": 1, "categoria": "medicamento", "nome": "Dipirona 500mg", "preco": "10.00", "estoque": 10, "fabricante": "Lab Saúde", "validade": "2027-12-31"}
```

`PATCH /produtos/1` (entrada; só o estoque muda)

```json
{"estoque": 50}
```

`PATCH /produtos/1` (saída, 200)

```json
{"id": 1, "categoria": "medicamento", "nome": "Dipirona 500mg", "preco": "10.00", "estoque": 50, "fabricante": "Lab Saúde", "validade": "2027-12-31"}
```

`POST /vendas` (entrada)

```json
{"itens": [{"produto_id": 1, "quantidade": 2}, {"produto_id": 1, "quantidade": 3}], "numero_receita": null}
```

`GET /vendas/1/total` (saída, 200)

```json
{"venda_id": 1, "total": "45.00"}
```

---

## 7. Tabela de Erros

| Exceção | HTTP | Quando acontece |
| --- | --- | --- |
| `NaoEncontrado` | 404 | produto ou venda com o id informado não existe |
| `Conflito` | 409 | venda acima do estoque (RN02); venda de produto vencido (RN05); exclusão de produto já vendido (RN06) |
| `DadoInvalido` | 422 | controlado sem receita (RN01); cadastro/alteração com validade vencida (RN05); preço ≤ 0, estoque negativo, nome vazio; `PATCH` sem campos; tipo de filtro inválido; venda sem itens |
| (validação do Pydantic) | 422 | formato errado (ex.: `estoque` não numérico, campo faltando no `PUT`, campo extra como `categoria` no `PUT`/`PATCH`) |

---

## 8. Testes

| Arquivo | O que cobre | Regra |
| --- | --- | --- |
| `tests/test_produto.py` | `Produto` não instancia (`TypeError`); desconto por categoria; receita; validade; estoque; `atualizar_campos` | RN03, RN05, RN02 |
| `tests/test_venda.py` | controlado sem receita; estoque insuficiente; agrupamento e total; produto vencido; preço congelado | RN01, RN02, RN04, RN05 |
| `tests/test_repositorio.py` | ids sequenciais; persistência após reinício; 404 do repositório | persistência |
| `tests/test_controllers.py` | venda baixa estoque; venda inválida não altera estoque; exclusão de vendido; PATCH parcial | RN06, PATCH |
| `tests/test_api.py` | 201, 404, 409, 422 pela API; rota de total; PUT; PATCH; persistência após reinício | todas |

Saída do `pytest`:

```text
[colar aqui a saída real de `pytest -v` rodada no clone limpo]
```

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

| **E2 · Regras** | `Venda`, `ItemVenda`, `produto_from_dict` e `Produto.atualizar_campos` | Implementar as regras RN01, RN02, RN04 e RN05 e a fábrica de produtos | [A preencher pelo grupo: o que foi revisado/alterado em relação à sugestão da IA] |
| **E3 · API** | `repositories/`, `controllers/`, `routes/`, `main.py`, rota `PATCH /produtos/{id}` e testes | Implementar a API em 4 camadas, persistência JSON e a alteração parcial | [A preencher pelo grupo: o que foi revisado/alterado em relação à sugestão da IA] |

---

## 11. Conclusão e Referências

### 11.1 Conclusão

O sistema cumpre o objetivo da prova: um backend em quatro camadas com classe abstrata, polimorfismo, composição, exceções próprias traduzidas para HTTP e persistência em JSON sem banco de dados. As regras RN01 a RN06 ficam nos models e nos controllers, e cada uma tem teste. A inclusão do `PATCH` permite corrigir um dado isolado (por exemplo só o estoque) sem reenviar o produto inteiro. Como evolução, o grupo poderia registrar entrada de estoque como operação própria e adicionar relatórios de vendas para o gerente.

### 11.2 Referências

- PYTHON SOFTWARE FOUNDATION. **Python 3 Documentation**. Disponível em: [https://docs.python.org/3/](https://docs.python.org/3/).
- TIANGOLO. **FastAPI Documentation**. Disponível em: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/).
- PYDANTIC. **Pydantic Documentation**. Disponível em: [https://docs.pydantic.dev/](https://docs.pydantic.dev/).
- ENCODE. **Uvicorn Documentation**. Disponível em: [https://www.uvicorn.org/](https://www.uvicorn.org/).
- PYTEST. **pytest Documentation**. Disponível em: [https://docs.pytest.org/](https://docs.pytest.org/).
