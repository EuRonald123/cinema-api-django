## API REST de Cinema — Grupo 12
**Tema:** Grupo 12 — Cinema (Controle de Sessões e Lotação de Salas)\
**Entrega:** 2

## Integrantes

| Integrante | Responsabilidade (Entrega 2) |
|---|---|
| Ronald Silva da Costa | Liderança, integração e qualidade/testes |
| Luis Gustavo Santana | Modelagem, migrations e Django Admin |
| Isac Guedes | API e regras de negócio |
| Mariana Silva | Documentação e evidências |
| Samuel Ryan | Melhorias e pontos extras |


## 1. Descrição do problema

Esta API REST foi desenvolvida para gerenciar as operações básicas de um sistema de cinema.

Na primeira entrega, o projeto permitia cadastrar e consultar sessões de cinema, incluindo informações sobre filme, sala, horário, preço e capacidade. Também oferecia filtros por filme e sala, controle de ocupação, venda de ingressos e resumo dos lugares disponíveis.

Na segunda entrega, a aplicação foi ampliada para oferecer o gerenciamento de quatro entidades: **Filmes, Salas, Sessões e Ingressos**.

Também foram implementados relacionamentos entre essas entidades, validações adicionais, novas rotas, proteção contra exclusão de registros relacionados e uma nova estrutura de banco de dados utilizando MySQL.

## 2. Tecnologias utilizadas

- Python 3.12 ou superior
- Django 6.0.11
- Django REST Framework 3.18.3
- MySQL 8.0
- mysqlclient 2.3.2
- python-dotenv 1.2.4
- Docker e Docker Compose
- Insomnia para testes manuais das requisições

## 3. Estrutura do projeto

```text
cinema-api-django/
├── config/
│   ├── settings.py
│   └── urls.py
├── docs/
│   ├── prints/
│   ├── insomnia_cinema_api_collections.yaml
│   ├── modelagem-e-funcionalidades.md
│   └── testes-e-exemplos.md
├── docker/
│   └── init/
├── sessoes/
│   ├── migrations/
│   ├── admin.py
│   ├── models.py
│   ├── serializers.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── .env.example
├── docker-compose.yml
├── manage.py
└── requirements.txt
```

## 4. Instalação e execução

### 4.1. Clonar o repositório

```bash
git clone https://github.com/EuRonald123/cinema-api-django.git
cd cinema-api-django
```

### 4.2. Criar e ativar o ambiente virtual

**Windows — PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação por política de execução, consulte a documentação da sua instalação do Python ou utilize o Git Bash.

**Windows — Git Bash:**

```bash
py -3.12 -m venv .venv
source .venv/Scripts/activate
```

**Linux ou macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4.3. Instalar as dependências

Com o ambiente virtual ativado:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4.4. Configurar as variáveis de ambiente

O projeto utiliza um arquivo `.env` para armazenar as configurações de conexão com o banco de dados.

Crie uma cópia do arquivo de exemplo:

**Windows — PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux, macOS ou Git Bash:**

```bash
cp .env.example .env
```

Edite o arquivo `.env` localmente e preencha as variáveis necessárias, utilizando os mesmos valores de conexão para o MySQL e para a aplicação.

As variáveis previstas no arquivo `.env.example` são:

```env
MYSQL_ROOT_PASSWORD=
MYSQL_DATABASE=cinema_db
MYSQL_USER=cinema_user
MYSQL_PASSWORD=
MYSQL_PORT=3306

DB_NAME=cinema_db
DB_USER=cinema_user
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

**Importante:** o arquivo `.env` contém configurações locais e não deve ser enviado ao GitHub. Utilize o `.env.example` como modelo, sem inserir senhas reais no repositório.

### 4.5. Iniciar o banco de dados MySQL

O projeto disponibiliza um arquivo `docker-compose.yml` para executar o MySQL 8.0 em um contêiner.

Com o Docker Desktop em execução, utilize:

```bash
docker compose up -d
```

Para verificar os contêineres:

```bash
docker compose ps
```

### 4.6. Aplicar as migrações

Após iniciar o banco de dados e configurar as variáveis de ambiente, execute:

```bash
python manage.py migrate
```

Esse comando aplica as migrações do Django e prepara as tabelas necessárias para o funcionamento da aplicação.

Para popular o banco com dados iniciais de exemplo (opcional):

```bash
python manage.py loaddata dados_iniciais
```

### 4.7. Criar um usuário administrativo (opcional)

```bash
python manage.py createsuperuser
```

Informe as credenciais localmente quando solicitado.

### 4.8. Executar a aplicação

```bash
python manage.py runserver
```

A API ficará disponível em:

`http://127.0.0.1:8000/`

O painel administrativo ficará disponível em:

`http://127.0.0.1:8000/admin/`

## 5. Evolução da Entrega 1 para a Entrega 2

A segunda entrega ampliou a estrutura inicial da API, adicionando novas entidades, relacionamentos e recursos de gerenciamento.

| Aspecto | Entrega 1 | Entrega 2 |
|---|---|---|
| Banco de dados | SQLite | MySQL 8.0 |
| Entidades principais | Sessão | Filme, Sala, Sessão e Ingresso |
| Filme e sala | Informações textuais na sessão | Relacionamentos por chave estrangeira |
| Ingressos | Controle de ocupação da sessão | Entidade própria para armazenar ingressos |
| API | CRUD de sessões | CRUD das quatro entidades |
| Validações | Regras básicas da sessão | Validações específicas para cada entidade |
| Exclusão | Remoção de sessões | Proteção contra exclusão de registros relacionados |
| Documentação | Endpoints de sessões | Modelagem, relacionamentos e novos endpoints |

### 5.1. Migração do SQLite para MySQL

Na Entrega 1, o projeto utilizava SQLite como banco de dados.

Na Entrega 2, a configuração foi modificada para utilizar MySQL 8.0, com conexão administrada por variáveis de ambiente e suporte à execução do banco por meio do Docker Compose.

As principais alterações foram:

- Substituição da configuração SQLite pelo mecanismo `django.db.backends.mysql`.
- Inclusão da dependência `mysqlclient`.
- Utilização de `python-dotenv` para carregar as variáveis do arquivo `.env`.
- Criação do arquivo `.env.example`.
- Configuração do MySQL no `docker-compose.yml`.
- Utilização de migrações do Django para criar e atualizar a estrutura das tabelas.

**Importante:** a mudança do mecanismo de banco de dados e a aplicação das migrações não significam, por si só, que os registros antigos do SQLite foram transferidos automaticamente para o MySQL. A transferência de dados existentes exige um procedimento específico.

### 5.2. Novas entidades

A modelagem passou a contar com quatro entidades:

- **Filme:** armazena os dados dos filmes disponíveis.
- **Sala:** armazena informações sobre as salas e suas capacidades.
- **Sessão:** relaciona um filme a uma sala em determinado horário.
- **Ingresso:** armazena os ingressos associados às sessões.

### 5.3. Relacionamentos

Os relacionamentos foram implementados utilizando `ForeignKey`:

- Um filme pode possuir várias sessões.
- Uma sala pode possuir várias sessões.
- Uma sessão pode possuir vários ingressos.

As chaves estrangeiras utilizam `on_delete=models.PROTECT`, impedindo a exclusão de registros que ainda estejam relacionados a outros registros.

## 6. Modelagem do banco de dados

### 6.1. Filme

Armazena as informações dos filmes.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador do filme |
| titulo | CharField | Nome do filme |
| duracao_min | PositiveIntegerField | Duração em minutos |
| classificacao | CharField | Classificação indicativa |
| sinopse | TextField | Descrição do filme |

### 6.2. Sala

Armazena os dados das salas de cinema.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador da sala |
| nome | CharField | Nome da sala, único |
| capacidade | PositiveIntegerField | Capacidade máxima |
| tipo | CharField | Tipo da sala: 2D, 3D ou IMAX |
| ativa | BooleanField | Indica se a sala está ativa |

### 6.3. Sessão

Representa a exibição de um filme em uma sala.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador da sessão |
| filme | ForeignKey | Referência ao filme |
| sala | ForeignKey | Referência à sala |
| horario | DateTimeField | Data e horário da sessão |
| preco_ingresso | DecimalField | Preço do ingresso |
| lugares_total | PositiveIntegerField | Total de lugares |
| lugares_ocupados | PositiveIntegerField | Lugares ocupados |
| legendado | BooleanField | Indica se a sessão é legendada |
| criado_em | DateTimeField | Data de criação |

### 6.4. Ingresso

Armazena os ingressos associados às sessões.

| Campo | Tipo | Descrição |
|---|---|---|
| id | Chave primária | Identificador do ingresso |
| sessao | ForeignKey | Referência à sessão |
| codigo | CharField | Código único do ingresso |
| assento | CharField | Identificação do assento |
| tipo | CharField | Inteira ou meia |
| valor_pago | DecimalField | Valor pago |
| data_compra | DateTimeField | Data da compra |

A combinação entre sessão e assento possui uma restrição de unicidade. Isso impede que o mesmo assento seja cadastrado mais de uma vez para a mesma sessão.

### 6.5. Diagrama de relacionamentos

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

### 6.6. Evidências no DBeaver

**Tabelas criadas no banco `cinema_db`:**

![Visualização das tabelas no DBeaver](docs/prints/Tables_DBeaver.png)

**Diagrama ER das entidades do projeto (View Diagram):**

![Diagrama ER das entidades no DBeaver](docs/prints/cinema_db_00.png)

**Diagrama completo do banco `cinema_db`:**

![Diagrama completo do banco de dados no DBeaver](docs/prints/cinema_db_completo.png)

## 7. Endpoints da API

As rotas estão organizadas por meio do Django REST Framework e seus ViewSets.

A URL-base é:

`http://127.0.0.1:8000/api/`

### 7.1. Filmes

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/filmes/` | Lista os filmes |
| POST | `/api/filmes/` | Cadastra um filme |
| GET | `/api/filmes/{id}/` | Consulta um filme |
| PUT | `/api/filmes/{id}/` | Substitui os dados de um filme |
| PATCH | `/api/filmes/{id}/` | Atualiza parcialmente um filme |
| DELETE | `/api/filmes/{id}/` | Exclui um filme, se não estiver relacionado |
| GET | `/api/filmes/estatisticas/` | Retorna estatísticas agregadas por filme (`annotate` com `Count` e `Sum`) |

### 7.2. Salas

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/salas/` | Lista as salas |
| POST | `/api/salas/` | Cadastra uma sala |
| GET | `/api/salas/{id}/` | Consulta uma sala |
| PUT | `/api/salas/{id}/` | Substitui os dados de uma sala |
| PATCH | `/api/salas/{id}/` | Atualiza parcialmente uma sala |
| DELETE | `/api/salas/{id}/` | Exclui uma sala, se não estiver relacionada |

### 7.3. Sessões

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/sessoes/` | Lista as sessões |
| POST | `/api/sessoes/` | Cadastra uma sessão |
| GET | `/api/sessoes/{id}/` | Consulta uma sessão |
| PUT | `/api/sessoes/{id}/` | Substitui os dados de uma sessão |
| PATCH | `/api/sessoes/{id}/` | Atualiza parcialmente uma sessão |
| DELETE | `/api/sessoes/{id}/` | Exclui uma sessão, se não possuir ingressos relacionados |
| POST | `/api/sessoes/{id}/vender_ingresso/` | Incrementa a ocupação quando há vaga |
| GET | `/api/sessoes/resumo/` | Retorna o resumo das sessões |

### 7.4. Ingressos

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/api/ingressos/` | Lista os ingressos |
| POST | `/api/ingressos/` | Cadastra um ingresso |
| GET | `/api/ingressos/{id}/` | Consulta um ingresso |
| PUT | `/api/ingressos/{id}/` | Substitui os dados de um ingresso |
| PATCH | `/api/ingressos/{id}/` | Atualiza parcialmente um ingresso |
| DELETE | `/api/ingressos/{id}/` | Exclui um ingresso |

Os códigos de resposta comuns são `200 OK`, `201 Created`, `204 No Content`, `400 Bad Request`, `404 Not Found` e `409 Conflict`, conforme a operação e as validações.

## 8. Filtros de sessões

A listagem de sessões permite utilizar os filtros `filme` e `sala`.

Exemplo:

```http
GET /api/sessoes/?filme=1&sala=1
GET /api/sessoes/?filme=Interestelar&sala=Sala%201
GET /api/ingressos/?sessao=1
```

Os filtros podem ser combinados.

O comportamento depende do valor informado:

- Quando o valor é numérico, a API interpreta como identificador do filme ou da sala.
- Quando o valor não é numérico, a API realiza uma busca parcial, sem diferenciar letras maiúsculas e minúsculas, pelo título do filme ou nome da sala.

## 9. Regras de negócio e validações

Os serializers e as views implementam validações para proteger os dados e manter a consistência das operações.

Entre as regras implementadas estão:

- A duração do filme deve ser maior que zero.
- A capacidade da sala deve ser maior que zero.
- O preço da sessão deve ser maior que zero.
- O total de lugares da sessão deve ser maior que zero.
- A quantidade de lugares ocupados não pode ultrapassar o total de lugares.
- O total de lugares da sessão não pode superar a capacidade da sala.
- Não é possível agendar uma sessão em uma sala inativa.
- O ingresso deve estar associado a uma sessão existente.
- O valor pago pelo ingresso deve ser maior que zero.
- O assento do ingresso é normalizado em maiúsculas (sem espaços extras) e não pode ficar vazio.
- O mesmo assento não pode ser cadastrado duas vezes na mesma sessão.
- Filmes, salas e sessões relacionados a outros registros não podem ser excluídos enquanto houver dependências protegidas.

### 9.1. Proteção contra exclusões

A API utiliza uma lógica de proteção para impedir a exclusão de filmes, salas ou sessões que possuam registros relacionados.

Quando a exclusão é impedida por essa regra, a API retorna `409 Conflict`, acompanhado de uma mensagem informando que o registro está em uso.

### 9.2. Venda de ingresso

A rota:

`POST /api/sessoes/{id}/vender_ingresso/`

verifica se ainda existem lugares disponíveis.

Quando há disponibilidade, a quantidade de lugares ocupados é incrementada em uma unidade.

Quando a sessão está lotada, a API retorna `409 Conflict`.

**Observação importante:** essa ação atualiza a ocupação da sessão, mas não cria automaticamente um registro na entidade `Ingresso`. O cadastro de um ingresso é realizado pela rota `/api/ingressos/`.

## 10. Formatos de requisição

### 10.1. Criar filme

`POST /api/filmes/`

```json
{
  "titulo": "Interestelar",
  "duracao_min": 169,
  "classificacao": "12",
  "sinopse": "Uma equipe realiza uma missão espacial."
}
```

### 10.2. Criar sala

`POST /api/salas/`

```json
{
  "nome": "Sala 1",
  "capacidade": 100,
  "tipo": "2d",
  "ativa": true
}
```

### 10.3. Criar sessão

`POST /api/sessoes/`

Os campos `filme` e `sala` recebem os IDs dos registros já cadastrados.

```json
{
  "filme": 1,
  "sala": 1,
  "horario": "2026-12-01T20:00:00-03:00",
  "preco_ingresso": "35.00",
  "lugares_total": 100,
  "lugares_ocupados": 0,
  "legendado": true
}
```

### 10.4. Criar ingresso

`POST /api/ingressos/`

```json
{
  "sessao": 1,
  "codigo": "ING001",
  "assento": "A01",
  "tipo": "inteira",
  "valor_pago": "35.00"
}
```

Os IDs utilizados nos exemplos são ilustrativos. Para realizar as requisições, os registros referenciados precisam existir previamente.

## 11. Resumo das sessões

A rota:

`GET /api/sessoes/resumo/`

retorna informações consolidadas sobre as sessões cadastradas.

Exemplo de resposta:

```json
{
  "total_sessoes": 3,
  "sessoes_legendadas": 2,
  "sessoes_lotadas": 1,
  "total_lugares": 230,
  "total_lugares_ocupados": 160,
  "lugares_disponiveis": 70
}
```

Os valores são calculados considerando todas as sessões cadastradas. Quando não existem sessões, os totais retornados são zero.

## 12. Django Admin

O projeto utiliza o Django Admin para facilitar o gerenciamento dos registros.

As entidades registradas no painel administrativo são:

- Filmes;
- Salas;
- Sessões;
- Ingressos.

O painel permite listar, consultar, pesquisar e administrar os registros. A administração de ingressos também pode ser realizada dentro da tela de uma sessão por meio de uma listagem integrada.

Para acessar:

`http://127.0.0.1:8000/admin/`

É necessário criar um usuário administrativo com:

```bash
python manage.py createsuperuser
```

## 13. Coleção do Insomnia e evidências

A coleção exportada do Insomnia está disponível em:

[`docs/insomnia_cinema_api_collections.yaml`](docs/insomnia_cinema_api_collections.yaml)

Para utilizá-la:

1. Instale e abra o Insomnia.
2. Importe o arquivo YAML da coleção.
3. Inicie a aplicação com `python manage.py runserver`.
4. Execute as requisições utilizando a URL-base `http://127.0.0.1:8000`.

As capturas de tela do banco de dados no DBeaver estão organizadas em:

[`docs/prints/`](docs/prints/)

A coleção do Insomnia já inclui as entidades, filtros e validações da Entrega 2.

## 14. Testes automatizados

Os testes automatizados do projeto estão organizados na aplicação `sessoes`.

Para executar os testes:

```bash
python manage.py test
```

Para executar somente os testes da aplicação:

```bash
python manage.py test sessoes
```

Os resultados dos testes executados, os cenários verificados e os exemplos de utilização estão documentados em `docs/testes-e-exemplos.md`.

Na execução realizada em 13/12/2026, os 40 testes da aplicação `sessoes` foram concluídos com sucesso.

## 15. Documentação complementar

A documentação técnica complementar está organizada na pasta `docs`.

- [`docs/modelagem-e-funcionalidades.md`](docs/modelagem-e-funcionalidades.md): detalhamento dos modelos, campos, relacionamentos, chaves estrangeiras, validações e regras de negócio.
- [`docs/testes-e-exemplos.md`](docs/testes-e-exemplos.md): cenários de testes, exemplos de execução e resultados comprovados.

---

**Projeto:** API REST de Cinema — Grupo 12\
**Entrega:** 2

**Repositório:** https://github.com/EuRonald123/cinema-api-django