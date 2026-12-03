# API REST de Cinema — Grupo 12

**Tema:** Grupo 12 — Cinema (Controle de Sessões e Lotação de Salas)
**Entrega:** 1

## Integrantes

| Integrante | Responsabilidade |
|---|---|
| `<Ronald Silva da Costa>` | Liderança / integração |
| `<Luis Gustavo Martins Santana>` | Modelagem e administração |
| `<Nome completo>` | API / regras de negócio |
| `<Samuel Ryan da Fonseca Anunciação>` | Qualidade e testes |
| `<Isac Guedes>`   | Documentação |

> Substitua os campos acima pelos nomes completos e papéis confirmados pelo grupo.

## Descrição do problema

Esta API REST permite cadastrar e consultar sessões de cinema, incluindo filme, sala, horário, preço e capacidade. O projeto também prevê controlar a venda de ingressos para respeitar a lotação e oferecer um resumo das sessões. No estado atual, o CRUD de sessões e validações básicas estão no código; filtros, venda de ingresso e resumo ainda aguardam implementação e validação.

## Tecnologias

- Python 3.12 ou superior
- Django 6.1
- Django REST Framework
- SQLite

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

Quando os testes automatizados forem adicionados, execute:

```bash
python manage.py test
```

## Endpoints

Os endpoints marcados como **Em desenvolvimento** fazem parte do contrato dos guias do projeto, mas ainda não estão implementados no código deste checkout. Os exemplos correspondentes abaixo registram o contrato esperado e precisam ser conferidos com a API e a coleção de testes antes da entrega final.

| Método | Endpoint | Descrição | Situação no checkout |
|---|---|---|---|
| GET | `/api/sessoes/` | Lista sessões; contrato prevê filtros `filme` e `sala` | CRUD presente; filtros em desenvolvimento |
| POST | `/api/sessoes/` | Cria uma sessão | Presente |
| GET | `/api/sessoes/{id}/` | Detalha uma sessão | Presente |
| PUT | `/api/sessoes/{id}/` | Substitui uma sessão | Presente |
| PATCH | `/api/sessoes/{id}/` | Atualiza uma sessão parcialmente | Presente |
| DELETE | `/api/sessoes/{id}/` | Remove uma sessão | Presente |
| POST | `/api/sessoes/{id}/vender_ingresso/` | Vende um ingresso sem exceder a lotação | Em desenvolvimento |
| GET | `/api/sessoes/resumo/` | Resume sessões, assentos e lotação | Em desenvolvimento |

A listagem atual retorna os objetos diretamente em uma lista. Paginação não está configurada neste checkout.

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

`id` e `criado_em` são gerados pelo sistema e somente para leitura. `lugares_ocupados` começa em zero e `legendado` em `true`, caso não sejam enviados na criação. O preço deve ser maior que zero, o total de lugares deve ser maior que zero e a ocupação não pode superar a capacidade.

## Exemplos de requisição e resposta

> Os exemplos de CRUD refletem o serializador e o `ModelViewSet` presentes no checkout. As respostas dinâmicas, a formatação final e os códigos devem ser confirmados com a aplicação em execução antes da entrega. Exemplos de filtros e rotas especiais são contratos planejados, ainda não disponíveis.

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

**Esperado pelo contrato:** `201 Created`, com o objeto da sessão incluindo `id` e `criado_em` gerados pelo servidor.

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

### Filtrar sessões — contrato planejado

Os filtros abaixo ainda não estão implementados neste checkout.

```http
GET http://127.0.0.1:8000/api/sessoes/?filme=Inter&sala=Sala%201
```

**Contrato esperado:** `200 OK`, retornando apenas sessões cujo filme contenha `Inter` e cuja sala contenha `Sala 1`.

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

O checkout valida preço positivo e ocupação dentro da capacidade. Por exemplo, o payload abaixo deve ser rejeitado:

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

**Esperado pelo contrato:** `400 Bad Request`, com mensagens de validação em português. O formato final do corpo deve ser confirmado na execução.

### Vender ingresso — contrato planejado

Esta ação ainda não está implementada.

```http
POST http://127.0.0.1:8000/api/sessoes/1/vender_ingresso/
```

**Contrato esperado quando há lugar:** `200 OK`.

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

Quando a sessão estiver lotada, o contrato prevê `409 Conflict`:

```json
{
  "erro": "Sessão lotada. Não há lugares disponíveis."
}
```

### Resumo das sessões — contrato planejado

A rota ainda não está implementada. O formato previsto para `GET /api/sessoes/resumo/` é:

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

Com o banco vazio, o contrato prevê todos os valores como zero.

### Recurso inexistente — `404 Not Found`

```http
GET http://127.0.0.1:8000/api/sessoes/9999/
```

O corpo do erro será documentado após validar a resposta real do DRF neste projeto.

## Coleção de testes e evidências

O guia de Qualidade prevê a coleção exportada em `docs/cinema_api_collection.json`, organizada por CRUD, filtros/resumo, venda de ingresso e cenários de erro. Esse arquivo ainda não está presente no checkout.

Quando a coleção estiver disponível, importe o arquivo no Postman, Insomnia ou Thunder Client e execute as requisições contra `http://127.0.0.1:8000`. Prints dos testes podem ser adicionados em `docs/prints/` após a execução e validação pela equipe.

## Próximas atualizações deste README

- Confirmar nomes e papéis dos cinco integrantes.
- Atualizar a tabela quando filtros, venda e resumo forem implementados.
- Validar todos os exemplos, status e corpos de resposta contra a API e os testes automatizados.
- Adicionar a coleção exportada e, se disponíveis, capturas dos testes.
- Conferir o resultado com o guia de documentação antes do Pull Request.
