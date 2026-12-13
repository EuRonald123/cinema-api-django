# Modelagem e Funcionalidades — API REST de Cinema

**Projeto:** API REST de Cinema — Grupo 12  
**Entrega:** 2

## 1. Introdução

Este documento apresenta a modelagem de dados e as funcionalidades implementadas na API REST de Cinema.

A aplicação foi desenvolvida utilizando Django e Django REST Framework. Sua estrutura permite administrar filmes, salas, sessões e ingressos, além de controlar a ocupação das sessões e consultar informações consolidadas.

O objetivo desta documentação é explicar como as entidades se relacionam, como os dados são validados e como as principais regras de negócio são executadas.

## 2. Tecnologias e componentes

- Python;
- Django;
- Django REST Framework;
- MySQL;
- mysqlclient;
- Django ORM.

## 3. Modelagem de dados

A aplicação possui quatro entidades principais:

- Filme;
- Sala;
- Sessão;
- Ingresso.

Cada entidade representa uma parte do funcionamento do sistema de cinema.

### 3.1. Modelo Filme

O modelo `Filme` armazena as informações dos filmes disponíveis para exibição.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador do filme |
| titulo | CharField | Título do filme, com até 150 caracteres |
| duracao_min | PositiveIntegerField | Duração do filme em minutos |
| classificacao | CharField | Classificação indicativa |
| sinopse | TextField | Descrição do filme |

A classificação indicativa utiliza opções predefinidas: Livre, 12, 14, 16 e 18 anos.

A ordenação padrão dos filmes é pelo título.

### 3.2. Modelo Sala

O modelo `Sala` representa as salas disponíveis no cinema.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador da sala |
| nome | CharField | Nome da sala, único, com até 30 caracteres |
| capacidade | PositiveIntegerField | Capacidade máxima da sala |
| tipo | CharField | Tipo da sala: 2D, 3D ou IMAX |
| ativa | BooleanField | Indica se a sala está ativa |

O campo `ativa` possui valor padrão `True`.

O nome da sala não pode ser repetido.

### 3.3. Modelo Sessao

O modelo `Sessao` representa a exibição de um filme em determinada sala.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador da sessão |
| filme | ForeignKey | Referência ao filme |
| sala | ForeignKey | Referência à sala |
| horario | DateTimeField | Data e horário da sessão |
| preco_ingresso | DecimalField | Preço do ingresso |
| lugares_total | PositiveIntegerField | Quantidade total de lugares |
| lugares_ocupados | PositiveIntegerField | Quantidade de lugares ocupados |
| legendado | BooleanField | Indica se a sessão é legendada |
| criado_em | DateTimeField | Data e hora de criação do registro |

O campo `lugares_ocupados` começa com valor padrão zero.

O campo `legendado` começa com valor padrão `True`.

O campo `criado_em` é preenchido automaticamente pelo Django no momento da criação.

A ordenação padrão das sessões é pelo horário.

### 3.4. Modelo Ingresso

O modelo `Ingresso` armazena os ingressos associados às sessões.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador do ingresso |
| sessao | ForeignKey | Referência à sessão |
| codigo | CharField | Código único do ingresso |
| assento | CharField | Identificação do assento |
| tipo | CharField | Tipo do ingresso: inteira ou meia |
| valor_pago | DecimalField | Valor pago pelo ingresso |
| data_compra | DateTimeField | Data e hora da compra |

O campo `codigo` possui restrição de unicidade.

O campo `data_compra` é preenchido automaticamente na criação do registro.

A ordenação padrão dos ingressos é pela data de compra, em ordem decrescente.

Também existe uma restrição que impede cadastrar o mesmo assento mais de uma vez na mesma sessão.

## 4. Relacionamentos entre as entidades

Os relacionamentos são estabelecidos por meio de chaves estrangeiras (`ForeignKey`).

### 4.1. Filme e Sessão

Um filme pode possuir várias sessões.

Cada sessão está associada a um único filme.

Relacionamento: um para muitos (1:N).

### 4.2. Sala e Sessão

Uma sala pode receber várias sessões.

Cada sessão está associada a uma única sala.

Relacionamento: um para muitos (1:N).

### 4.3. Sessão e Ingresso

Uma sessão pode possuir vários ingressos.

Cada ingresso pertence a uma única sessão.

Relacionamento: um para muitos (1:N).

### 4.4. Diagrama de relacionamentos

```mermaid
erDiagram
    FILME ||--o{ SESSAO : possui
    SALA ||--o{ SESSAO : recebe
    SESSAO ||--o{ INGRESSO : possui

    FILME {
        int id PK
        string titulo
        int duracao_min
        string classificacao
        text sinopse
    }

    SALA {
        int id PK
        string nome
        int capacidade
        string tipo
        boolean ativa
    }

    SESSAO {
        int id PK
        int filme_id FK
        int sala_id FK
        datetime horario
        decimal preco_ingresso
        int lugares_total
        int lugares_ocupados
        boolean legendado
        datetime criado_em
    }

    INGRESSO {
        int id PK
        int sessao_id FK
        string codigo
        string assento
        string tipo
        decimal valor_pago
        datetime data_compra
    }
```


#### Diagrama visual do banco de dados

![Diagrama completo do banco de dados](prints/cinema_db_completo.png)

#### Diagrama complementar

![Versão inicial do diagrama do banco de dados](prints/cinema_db_00.png)

#### Estrutura das tabelas no DBeaver

![Visualização das tabelas no DBeaver](prints/Tables_DBeaver.png)
## 5. Chaves estrangeiras e proteção de registros

As relações entre as entidades utilizam `ForeignKey`.

As chaves estrangeiras dos modelos `Sessao` e `Ingresso` utilizam `on_delete=models.PROTECT`.

Esse comportamento impede a exclusão de um registro que ainda esteja sendo utilizado por outro registro relacionado.

Exemplos:

- Um filme não pode ser excluído enquanto possuir sessões relacionadas.
- Uma sala não pode ser excluída enquanto possuir sessões relacionadas.
- Uma sessão não pode ser excluída enquanto possuir ingressos relacionados.

Essa proteção evita a remoção de dados que ainda são necessários para manter a integridade dos relacionamentos.

## 6. Serializers e validações

Os serializers são responsáveis por converter os dados recebidos pela API, validar as informações e preparar os registros para persistência no banco de dados.

### 6.1. FilmeSerializer

Responsável pela validação dos dados dos filmes.

Regra implementada:

- A duração do filme deve ser maior que zero.

O identificador `id` é somente leitura.

### 6.2. SalaSerializer

Responsável pela validação dos dados das salas.

Regra implementada:

- A capacidade da sala deve ser maior que zero.

O identificador `id` é somente leitura.

### 6.3. SessaoSerializer

Responsável pela validação das sessões.

Regras implementadas:

- O filme informado deve existir.
- A sala informada deve existir.
- O preço do ingresso deve ser maior que zero.
- O total de lugares deve ser maior que zero.
- Os lugares ocupados não podem ultrapassar o total de lugares.
- O total de lugares da sessão não pode ultrapassar a capacidade da sala.

Os campos `id` e `criado_em` são somente leitura.

Os relacionamentos com filme e sala são informados por seus respectivos identificadores.

### 6.4. IngressoSerializer

Responsável pela validação dos ingressos.

Regras implementadas:

- A sessão informada deve existir.
- O valor pago deve ser maior que zero.
- O mesmo assento não pode ser cadastrado duas vezes na mesma sessão.

A verificação de assentos considera a sessão e o assento informado.

Durante uma atualização, o próprio ingresso é excluído da consulta de duplicidade, evitando que ele seja considerado um conflito consigo mesmo.

Os campos `id` e `data_compra` são somente leitura.

### 6.5. Restrição de unicidade no banco de dados

Além da validação realizada pelo serializer, o modelo `Ingresso` possui uma `UniqueConstraint`:

`unique_assento_por_sessao`

Essa restrição garante que a combinação entre sessão e assento seja única no banco de dados.

## 7. Views e funcionalidades da API

As views definem como as requisições são processadas e como as funcionalidades do sistema são executadas.

### 7.1. FilmeViewSet

Gerencia as operações CRUD de filmes:

- Listar filmes;
- Consultar um filme;
- Cadastrar um filme;
- Atualizar um filme;
- Excluir um filme.

Utiliza `FilmeSerializer` para validar os dados.

Também utiliza `ProtectDeleteMixin` para impedir exclusões protegidas.

### 7.2. SalaViewSet

Gerencia as operações CRUD de salas.

Utiliza `SalaSerializer` e `ProtectDeleteMixin`.

### 7.3. SessaoViewSet

Gerencia as operações CRUD de sessões.

Também implementa os filtros por filme e sala e a ação personalizada de venda de ingresso.

#### Filtros por filme

O parâmetro `filme` pode receber:

- Um número, interpretado como identificador do filme;
- Um texto, utilizado para pesquisar parte do título.

A busca textual utiliza `icontains`, permitindo correspondência parcial sem diferenciar letras maiúsculas e minúsculas.

#### Filtros por sala

O parâmetro `sala` pode receber:

- Um número, interpretado como identificador da sala;
- Um texto, utilizado para pesquisar parte do nome da sala.

Os filtros de filme e sala podem ser utilizados separadamente ou em conjunto.

### 7.4. Venda de ingresso

A ação personalizada `vender_ingresso` é disponibilizada por meio da rota:

`POST /api/sessoes/{id}/vender_ingresso/`

O funcionamento é:

1. A API localiza a sessão pelo identificador.
2. Verifica se os lugares ocupados já alcançaram o total de lugares.
3. Se a sessão estiver lotada, retorna `409 Conflict`.
4. Se houver disponibilidade, incrementa a quantidade de lugares ocupados.
5. Salva a alteração no banco de dados.
6. Retorna os dados atualizados da sessão.

Quando há disponibilidade, a resposta utiliza o código `200 OK`.

**Observação:** a ação atualiza o campo `lugares_ocupados`, mas não cria automaticamente um registro na entidade `Ingresso`. O cadastro de ingressos é realizado separadamente pela rota `/api/ingressos/`.

### 7.5. IngressoViewSet

Gerencia as operações CRUD dos ingressos.

Também permite filtrar os registros pelo identificador da sessão, utilizando o parâmetro `sessao`.

Exemplo:

`GET /api/ingressos/?sessao=1`

Quando o valor informado é numérico, a API filtra os ingressos pelo ID da sessão.

Quando o valor não é numérico, a consulta retorna uma lista vazia.

### 7.6. Resumo das sessões

A função `resumo_sessoes` apresenta informações consolidadas sobre as sessões cadastradas.

Rota:

`GET /api/sessoes/resumo/`

Os indicadores retornados são:

| Campo | Descrição |
|---|---|
| total_sessoes | Quantidade total de sessões |
| sessoes_legendadas | Quantidade de sessões legendadas |
| sessoes_lotadas | Quantidade de sessões lotadas |
| total_lugares | Soma dos lugares totais |
| total_lugares_ocupados | Soma dos lugares ocupados |
| lugares_disponiveis | Diferença entre lugares totais e ocupados |

Uma sessão é considerada lotada quando a quantidade de lugares ocupados é igual ou superior ao total de lugares.

Quando não existem sessões cadastradas, os valores das somas são retornados como zero.

## 8. Rotas e organização da API

As rotas são organizadas utilizando o `DefaultRouter` do Django REST Framework.

O arquivo `sessoes/urls.py` registra os seguintes ViewSets:

- `filmes`;
- `salas`;
- `sessoes`;
- `ingressos`.

A rota personalizada do resumo é declarada separadamente:

`/sessoes/resumo/`

No arquivo `config/urls.py`, as rotas da aplicação são incluídas sob o prefixo `/api/`.

Assim, a URL-base da API é:

`http://127.0.0.1:8000/api/`

### 8.1. Endpoints de filmes

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/api/filmes/` | Listar filmes |
| POST | `/api/filmes/` | Cadastrar filme |
| GET | `/api/filmes/{id}/` | Consultar filme |
| PUT | `/api/filmes/{id}/` | Atualizar filme |
| PATCH | `/api/filmes/{id}/` | Atualizar parcialmente |
| DELETE | `/api/filmes/{id}/` | Excluir filme |

### 8.2. Endpoints de salas

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/api/salas/` | Listar salas |
| POST | `/api/salas/` | Cadastrar sala |
| GET | `/api/salas/{id}/` | Consultar sala |
| PUT | `/api/salas/{id}/` | Atualizar sala |
| PATCH | `/api/salas/{id}/` | Atualizar parcialmente |
| DELETE | `/api/salas/{id}/` | Excluir sala |

### 8.3. Endpoints de sessões

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/api/sessoes/` | Listar sessões |
| POST | `/api/sessoes/` | Cadastrar sessão |
| GET | `/api/sessoes/{id}/` | Consultar sessão |
| PUT | `/api/sessoes/{id}/` | Atualizar sessão |
| PATCH | `/api/sessoes/{id}/` | Atualizar parcialmente |
| DELETE | `/api/sessoes/{id}/` | Excluir sessão |
| POST | `/api/sessoes/{id}/vender_ingresso/` | Incrementar ocupação |
| GET | `/api/sessoes/resumo/` | Consultar resumo |

### 8.4. Endpoints de ingressos

| Método | Endpoint | Funcionalidade |
|---|---|---|
| GET | `/api/ingressos/` | Listar ingressos |
| POST | `/api/ingressos/` | Cadastrar ingresso |
| GET | `/api/ingressos/{id}/` | Consultar ingresso |
| PUT | `/api/ingressos/{id}/` | Atualizar ingresso |
| PATCH | `/api/ingressos/{id}/` | Atualizar parcialmente |
| DELETE | `/api/ingressos/{id}/` | Excluir ingresso |

## 9. Django Admin

O Django Admin permite administrar os registros por meio de uma interface administrativa.

As quatro entidades estão registradas:

- Filme;
- Sala;
- Sessão;
- Ingresso.

### 9.1. Administração de filmes

Apresenta:

- Identificador;
- Título;
- Duração;
- Classificação.

Também permite filtrar pela classificação e pesquisar pelo título ou sinopse.

### 9.2. Administração de salas

Apresenta:

- Identificador;
- Nome;
- Capacidade;
- Tipo;
- Situação da sala.

Permite filtrar pelo tipo e pela situação, além de pesquisar pelo nome.

### 9.3. Administração de sessões

Apresenta informações sobre:

- Filme;
- Sala;
- Horário;
- Preço;
- Lugares ocupados;
- Lugares totais;
- Legenda.

Permite filtrar por sala, legenda e horário.

Também utiliza uma listagem integrada de ingressos por meio de `IngressoInline`, permitindo visualizar e administrar ingressos na tela da sessão.

### 9.4. Administração de ingressos

Apresenta:

- Código;
- Sessão;
- Assento;
- Tipo;
- Valor pago;
- Data da compra.

Permite filtrar por tipo, sessão e data da compra, além de pesquisar pelo código, assento ou título do filme relacionado à sessão.

## 10. Tratamento de erros e respostas HTTP

A API utiliza códigos HTTP para indicar o resultado das operações.

| Código | Significado | Situação |
|---|---|---|
| 200 | OK | Operação realizada com sucesso |
| 201 | Created | Registro criado |
| 204 | No Content | Exclusão realizada sem corpo de resposta |
| 400 | Bad Request | Dados inválidos |
| 404 | Not Found | Registro não encontrado |
| 409 | Conflict | Operação impedida por conflito ou regra de negócio |

Na proteção contra exclusões, o sistema captura `ProtectedError` e retorna `409 Conflict`.

Na ação de venda, o mesmo código é utilizado quando a sessão está lotada.

## 11. Evolução da modelagem na Entrega 2

A Entrega 2 amplia a estrutura da aplicação ao trabalhar com entidades específicas para filmes, salas, sessões e ingressos.

A modelagem passa a representar os relacionamentos por meio de chaves estrangeiras, em vez de armazenar apenas os nomes de filmes e salas diretamente na sessão.

Essa organização permite:

- Reutilizar os registros de filmes e salas em várias sessões;
- Relacionar ingressos às respectivas sessões;
- Aplicar restrições de integridade referencial;
- Impedir duplicidade de assentos na mesma sessão;
- Realizar consultas e filtros utilizando relacionamentos.

A configuração do banco de dados também foi direcionada ao MySQL. A alteração da configuração do banco e das migrações de estrutura não significa, por si só, que os registros antigos do SQLite foram transferidos automaticamente para o MySQL.

## 12. Considerações finais

A modelagem da API REST de Cinema organiza as informações em quatro entidades relacionadas.

Os serializers realizam validações antes da persistência dos dados, enquanto as views executam as operações e regras de negócio.

O uso de chaves estrangeiras, restrições de unicidade e proteção contra exclusões contribui para a integridade dos dados.

A estrutura de rotas disponibiliza operações CRUD, filtros, controle de ocupação e resumo das sessões.

O Django Admin complementa a aplicação ao oferecer uma interface para gerenciamento das entidades.