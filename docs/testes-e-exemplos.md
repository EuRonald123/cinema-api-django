# Testes e Exemplos da API Cinema

## 1. Objetivo

Este documento apresenta os testes automatizados da API Cinema, os principais cenários de validação e exemplos de utilização dos endpoints.

A documentação contempla as operações de filmes, salas, sessões e ingressos, além dos filtros, da venda de ingressos e do resumo das sessões.

## 2. Como executar os testes

Para executar os testes automatizados do aplicativo `sessoes`, utilize:

```bash
python manage.py test sessoes
```

### Resultado da execução

Execução realizada em 12/12/2026:

```text
Found 37 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
.....................................
----------------------------------------------------------------------
Ran 37 tests in 0.652s

OK
Destroying test database for alias 'default'...
```

**Resultado:** 37 testes executados com sucesso, sem falhas ou erros.

O Django criou um banco de dados temporário para os testes e o removeu ao finalizar a execução.

## 3. Funcionalidades verificadas

### 3.1. Sessões

Os testes verificam:

- Listagem de sessões.
- Cadastro de sessões.
- Geração automática de identificador e data de criação.
- Consulta de uma sessão específica.
- Atualização completa com PUT.
- Atualização parcial com PATCH.
- Exclusão de sessões.
- Resposta 404 para sessão inexistente.
- Resposta 400 para dados inválidos.
- Resposta 405 para método não permitido.

### 3.2. Validações

Foram testadas as seguintes regras:

- O preço do ingresso deve ser maior que zero.
- A quantidade de lugares ocupados não pode ultrapassar a quantidade total.
- O cadastro e a atualização de sessões devem respeitar essas validações.

### 3.3. Filtros de sessões

A API permite pesquisar sessões pelos parâmetros:

| Parâmetro | Funcionamento |
|---|---|
| `filme` | Pesquisa pelo nome do filme ou pelo ID. |
| `sala` | Pesquisa pelo nome da sala ou pelo ID. |

Também é possível combinar os dois filtros.

Exemplos:

```http
GET /api/sessoes/?filme=Inter
GET /api/sessoes/?sala=Sala%201
GET /api/sessoes/?filme=Inter&sala=Sala%201
```

### 3.4. Venda de ingressos

A venda é realizada por uma ação específica vinculada à sessão:

```http
POST /api/sessoes/1/vender_ingresso/
```

Não é necessário enviar um corpo JSON para essa operação.

Comportamentos testados:

- Quando existe vaga, a operação retorna HTTP 200 e incrementa a quantidade de lugares ocupados.
- Quando a sessão está lotada, retorna HTTP 409.
- Quando a sessão não existe, retorna HTTP 404.

**Observação:** a ação `vender_ingresso` atualiza a quantidade de lugares ocupados da sessão. Ela não cria, por si só, um registro na tabela de ingressos.

### 3.5. Resumo das sessões

Endpoint:

```http
GET /api/sessoes/resumo/
```

O resumo apresenta:

- Total de sessões.
- Quantidade de sessões legendadas.
- Quantidade de sessões lotadas.
- Total de lugares.
- Total de lugares ocupados.
- Total de lugares disponíveis.

Exemplo de resposta verificado nos testes:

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

Quando não existem sessões cadastradas, os valores do resumo retornam zero.

## 4. Exemplos dos endpoints

Considerando a API disponível localmente em `http://127.0.0.1:8000`:

| Recurso | Método | Endpoint |
|---|---|---|
| Filmes | GET | `/api/filmes/` |
| Filmes | POST | `/api/filmes/` |
| Salas | GET | `/api/salas/` |
| Salas | POST | `/api/salas/` |
| Sessões | GET | `/api/sessoes/` |
| Sessões | POST | `/api/sessoes/` |
| Sessão específica | GET | `/api/sessoes/{id}/` |
| Atualizar sessão | PUT | `/api/sessoes/{id}/` |
| Atualizar parcialmente | PATCH | `/api/sessoes/{id}/` |
| Excluir sessão | DELETE | `/api/sessoes/{id}/` |
| Ingressos | GET | `/api/ingressos/` |
| Ingressos | POST | `/api/ingressos/` |
| Resumo | GET | `/api/sessoes/resumo/` |
| Vender ingresso | POST | `/api/sessoes/{id}/vender_ingresso/` |

Os endpoints utilizam os métodos HTTP correspondentes às operações de consulta, cadastro, atualização e exclusão.

## 5. Exemplo de cadastro de sessão

Requisição:

```http
POST /api/sessoes/
Content-Type: application/json
```

Corpo enviado:

```json
{
  "filme": "Filme de teste",
  "sala": "Sala 1",
  "horario": "2030-05-01T20:00:00-03:00",
  "preco_ingresso": "25.50",
  "lugares_total": 100,
  "lugares_ocupados": 10,
  "legendado": true
}
```

O teste verifica se o cadastro válido retorna HTTP 201 e se os campos `id` e `criado_em` são gerados automaticamente.

## 6. Integridade dos dados

Os testes também verificam a proteção dos relacionamentos entre os registros.

A exclusão de filmes, salas ou sessões que possuem registros dependentes deve ser impedida, retornando HTTP 409.

Essa proteção evita a remoção de dados que ainda são utilizados por outros registros.

## 7. Conclusão

A execução dos 37 testes automatizados apresentou resultado positivo.

Os testes verificaram operações CRUD, validações, filtros, regras de venda de ingressos, resumo das sessões e integridade dos relacionamentos.

O resultado `OK` demonstra que todos os cenários automatizados existentes passaram na execução realizada em 12/12/2026.

A aprovação dos testes não substitui testes manuais ou a verificação de todos os possíveis cenários de utilização da API.
