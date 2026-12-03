# API REST de Cinema — Grupo 12

**Tema:** Grupo 12 — Cinema (Controle de Sessões e Lotação de Salas)
**Entrega:** 1

## Integrantes

| Integrante | Responsabilidade |
|---|---|
| Ronald Silva da Costa | Liderança / integração |
| Luis Gustavo Martins Santana | Modelagem, administração e testes automatizados |
| Ronald Silva e Mariana Silva | API / regras de negócio |
| Samuel Ryan e Luis Gustavo | Qualidade e testes |
| Isac Guedes | Documentação |

> Os testes automatizados foram implementados por Luis Gustavo Martins Santana, com responsabilidade de qualidade e testes compartilhada com Samuel Ryan da Fonseca Anunciação.

## Descrição do problema

Esta API REST permite cadastrar e consultar sessões de cinema, incluindo filme, sala, horário, preço e capacidade. A API também filtra sessões por filme e sala, registra vendas de ingressos sem ultrapassar a lotação e fornece um resumo da ocupação e dos lugares disponíveis.

## Tecnologias

- Python 3.12 ou superior
- Django 6.1.3
- Django REST Framework 3.18.3
- SQLite

## Estrutura do projeto

```text
cinema-api-django/
├── config/                 # Configurações e URLs principais do Django
├── docs/
│   ├── prints/             # Capturas das requisições e respostas
│   └── insomnia_cinema_api_collections.yaml
├── sessoes/
│   ├── migrations/         # Migrações do banco de dados
│   ├── admin.py            # Configuração do Django Admin
│   ├── models.py           # Modelo de sessão de cinema
│   ├── serializers.py      # Serialização e validações da API
│   ├── tests.py            # Testes automatizados da API
│   ├── urls.py             # Rotas da aplicação
│   └── views.py            # Endpoints e regras de negócio
├── manage.py
└── requirements.txt
```
## Instalação e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/EuRonald123/cinema-api-django.git
cd cinema-api-django
```

### 2. Criar e ativar o ambiente virtual

**Windows — PowerShell:**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear a ativação por política de execução, consulte a documentação da sua instalação do Python ou use o Git Bash.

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

### 3. Instalar dependências e preparar o banco

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
```

### 4. (Opcional) Criar um usuário do Django Admin

```bash
python manage.py createsuperuser
```

Informe as credenciais localmente quando solicitado. Não compartilhe nem inclua usuário ou senha neste README.

### 5. Executar a aplicação

```bash
python manage.py runserver
```

A API ficará disponível em `http://127.0.0.1:8000/`. O painel administrativo fica em `http://127.0.0.1:8000/admin/`.

### 6. Executar os testes

O projeto possui 21 testes automatizados para CRUD, validações, filtros, resumo, venda de ingressos e respostas para recursos inexistentes. Execute todos com:

```bash
python manage.py test
```

## Endpoints

Os endpoints abaixo estão implementados no projeto. A listagem aceita filtros opcionais por filme e sala; as rotas de venda de ingresso e resumo também estão disponíveis.

| Método | Endpoint | Descrição | Sucesso | Erros comuns |
|---|---|---|---|---|
| GET | `/api/sessoes/` | Lista sessões; aceita os filtros opcionais `?filme=` e `?sala=` | `200 OK` | — |
| POST | `/api/sessoes/` | Cria uma sessão | `201 Created` | `400 Bad Request` |
| GET | `/api/sessoes/{id}/` | Detalha uma sessão | `200 OK` | `404 Not Found` |
| PUT | `/api/sessoes/{id}/` | Substitui uma sessão | `200 OK` | `400 Bad Request`, `404 Not Found` |
| PATCH | `/api/sessoes/{id}/` | Atualiza uma sessão parcialmente | `200 OK` | `400 Bad Request`, `404 Not Found` |
| DELETE | `/api/sessoes/{id}/` | Remove uma sessão | `204 No Content` | `404 Not Found` |
| POST | `/api/sessoes/{id}/vender_ingresso/` | Vende um ingresso se houver lugar disponível | `200 OK` | `404 Not Found`, `405 Method Not Allowed`, `409 Conflict` |
| GET | `/api/sessoes/resumo/` | Retorna totais de sessões, lotação e lugares disponíveis | `200 OK` | `405 Method Not Allowed` para outros métodos |

A listagem retorna os objetos diretamente em uma lista. Os filtros `filme` e `sala` usam correspondência parcial sem diferenciar maiúsculas de minúsculas e podem ser combinados. Paginação não está configurada. As sessões são ordenadas pelo horário, da mais próxima para a mais distante. O endpoint de resumo considera todas as sessões cadastradas e não aceita filtros.

## Formato de uma sessão

Os campos retornados pelo serializador são:

```json
{
  "id": 1,
  "filme": "Interestelar",
  "sala": "Sala 1",
  "horario": "2026-12-01T20:00:00-03:00",
  "preco_ingresso": "35.00",
  "lugares_total": 100,
  "lugares_ocupados": 0,
  "legendado": true,
  "criado_em": "2026-12-01T10:15:00-03:00"
}
```

`id` e `criado_em` são gerados pelo sistema e somente para leitura. `lugares_ocupados` começa em zero e `legendado` em `true`, caso não sejam enviados na criação. O preço deve ser maior que zero, o total de lugares deve ser maior que zero e a ocupação não pode superar a capacidade. `filme` aceita até 150 caracteres e `sala` até 50. O horário deve usar um formato de data e hora reconhecido pelo Django REST Framework; recomenda-se ISO 8601 com fuso horário.

## Django Admin

O modelo de sessões também pode ser gerenciado em `http://127.0.0.1:8000/admin/`. Crie um usuário com `python manage.py createsuperuser` e entre no painel para listar e pesquisar sessões por filme e sala, além de filtrar por sala, idioma legendado e horário.

## Exemplos de requisição e resposta

> Os exemplos refletem as rotas e regras implementadas no código. Os testes automatizados correspondentes podem ser executados com `python manage.py test`.

### Criar sessão — `POST /api/sessoes/`

```http
POST http://127.0.0.1:8000/api/sessoes/
Content-Type: application/json
```

```json
{
  "filme": "Interestelar",
  "sala": "Sala 1",
  "horario": "2026-12-01T20:00:00-03:00",
  "preco_ingresso": "35.00",
  "lugares_total": 100,
  "lugares_ocupados": 0,
  "legendado": true
}
```

**Resposta:** `201 Created`, com o objeto da sessão incluindo `id` e `criado_em` gerados pelo servidor.

### Listar sessões — `GET /api/sessoes/`

```http
GET http://127.0.0.1:8000/api/sessoes/
```

**Esperado:** `200 OK`, com uma lista de sessões. Exemplo de formato quando há um registro:

```json
[
  {
    "id": 1,
    "filme": "Interestelar",
    "sala": "Sala 1",
    "horario": "2026-12-01T20:00:00-03:00",
    "preco_ingresso": "35.00",
    "lugares_total": 100,
    "lugares_ocupados": 0,
    "legendado": true,
    "criado_em": "2026-12-01T10:15:00-03:00"
  }
]
```

### Filtrar sessões

Os filtros podem ser usados separadamente ou em conjunto. A busca por filme e sala ignora maiúsculas e minúsculas e aceita correspondência parcial.

```http
GET http://127.0.0.1:8000/api/sessoes/?filme=Inter&sala=Sala%201
```

**Esperado:** `200 OK`, retornando apenas sessões cujo filme contenha `Inter` e cuja sala contenha `Sala 1`.

### Consultar sessão por ID — `GET /api/sessoes/{id}/`

```http
GET http://127.0.0.1:8000/api/sessoes/1/
```

**Esperado:** `200 OK` e o objeto da sessão. Para um ID inexistente, o contrato prevê `404 Not Found`.

### Substituir sessão — `PUT /api/sessoes/{id}/`

O `PUT` exige os campos obrigatórios da sessão.

```http
PUT http://127.0.0.1:8000/api/sessoes/1/
Content-Type: application/json
```

```json
{
  "filme": "Interestelar",
  "sala": "Sala 2",
  "horario": "2026-12-02T19:30:00-03:00",
  "preco_ingresso": "40.00",
  "lugares_total": 90,
  "lugares_ocupados": 10,
  "legendado": false
}
```

**Esperado:** `200 OK` com a sessão atualizada.

### Atualizar parcialmente — `PATCH /api/sessoes/{id}/`

```http
PATCH http://127.0.0.1:8000/api/sessoes/1/
Content-Type: application/json
```

```json
{
  "preco_ingresso": "38.00"
}
```

**Esperado:** `200 OK`; os demais campos permanecem inalterados.

### Remover sessão — `DELETE /api/sessoes/{id}/`

```http
DELETE http://127.0.0.1:8000/api/sessoes/1/
```

**Esperado:** `204 No Content`, sem corpo de resposta. Um novo GET para o mesmo ID deve retornar `404 Not Found`.

### Erros de validação — `400 Bad Request`

A API valida preço positivo e ocupação dentro da capacidade. Por exemplo, o payload abaixo deve ser rejeitado:

```json
{
  "filme": "Interestelar",
  "sala": "Sala 1",
  "horario": "2026-12-01T20:00:00-03:00",
  "preco_ingresso": "-5.00",
  "lugares_total": 100,
  "lugares_ocupados": 101,
  "legendado": true
}
```

**Resposta:** `400 Bad Request`, com mensagens de validação em português nos campos inválidos.

### Vender ingresso

Esta ação registra a venda de um ingresso e incrementa `lugares_ocupados` em uma unidade quando ainda há lugares disponíveis.

```http
POST http://127.0.0.1:8000/api/sessoes/1/vender_ingresso/
```

**Quando há lugar:** `200 OK`.

```json
{
  "mensagem": "Ingresso vendido com sucesso.",
  "sessao": {
    "id": 1,
    "filme": "Interestelar",
    "sala": "Sala 1",
    "horario": "2026-12-01T20:00:00-03:00",
    "preco_ingresso": "35.00",
    "lugares_total": 100,
    "lugares_ocupados": 1,
    "legendado": true,
    "criado_em": "2026-12-01T10:15:00-03:00"
  }
}
```

Quando a sessão estiver lotada, a API retorna `409 Conflict`:

```json
{
  "erro": "Sessão lotada. Não há lugares disponíveis."
}
```

### Resumo das sessões

`GET /api/sessoes/resumo/` retorna o total de sessões, sessões legendadas, sessões lotadas, lugares totais, lugares ocupados e lugares disponíveis:

```json
{
  "total_sessoes": 3,
  "sessoes_legendadas": 2,
  "sessoes_lotadas": 1,
  "total_lugares": 200,
  "total_lugares_ocupados": 145,
  "lugares_disponiveis": 55
}
```

Com o banco vazio, todos os valores retornados são zero.

### Recurso inexistente — `404 Not Found`

```http
GET http://127.0.0.1:8000/api/sessoes/9999/
```

O DRF retorna `404 Not Found` para um identificador inexistente.

## Coleção do Insomnia e evidências

A coleção exportada está em [`docs/insomnia_cinema_api_collections.yaml`](docs/insomnia_cinema_api_collections.yaml). Ela está organizada em grupos para CRUD de sessões, filtros e resumo, venda de ingresso e cenários de erro. Para utilizá-la:

1. Instale e abra o Insomnia.
2. Importe o arquivo YAML da coleção.
3. Inicie a API localmente com `python manage.py runserver`.
4. Execute as requisições contra `http://127.0.0.1:8000`.

As capturas de tela de requisições e respostas estão disponíveis em [`docs/prints/`](docs/prints/).
## Cobertura dos testes

Os testes em `sessoes/tests.py` verificam:

- operações CRUD, campos gerados pelo servidor e respostas para identificadores inexistentes;
- validação de preço positivo, capacidade maior que zero e ocupação dentro do limite;
- filtros por filme e sala, individualmente e em conjunto;
- resumo com sessões cadastradas e com o banco vazio;
- venda de ingresso com vaga disponível, sessão lotada e identificador inexistente.

Para executar apenas os testes da aplicação `sessoes`, use:

```bash
python manage.py test sessoes
```

- Validar todos os exemplos, status e corpos de resposta com a API em execução e atualizar esta documentação se o comportamento mudar.
- Adicionar a coleção exportada e, se disponíveis, capturas dos testes.
- Conferir o resultado com o guia de documentação antes do Pull Request.
