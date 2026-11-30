# API da Biblioteca

API REST em Python com FastAPI para consultar o acervo de uma biblioteca. O acervo fica em memória e reúne obras da literatura brasileira e latino-americana, algumas disponíveis para empréstimo e outras não.

## Requisitos

- Python 3.10 ou mais recente
- Dependências listadas em `requirements.txt` (versões fixadas)

## Instalação

**Windows (PowerShell)**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação, execute antes `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`. No `cmd.exe`, ative com `.venv\Scripts\activate.bat`.

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Execução

Com o ambiente virtual ativado:

```bash
uvicorn biblioteca.main:app --reload
```

| Recurso | URL                           |
|---------|-------------------------------|
| API     | http://127.0.0.1:8000/livros  |
| Swagger | http://127.0.0.1:8000/docs    |
| ReDoc   | http://127.0.0.1:8000/redoc   |

## Endpoints

| Método | Rota                 | Descrição              | Respostas     |
|--------|----------------------|------------------------|---------------|
| GET    | `/livros`            | Lista todos os livros  | 200           |
| GET    | `/livros/{livro_id}` | Busca um livro pelo id | 200, 404, 422 |

### Modelo `Livro`

| Campo            | Tipo   | Regra                                   |
|------------------|--------|-----------------------------------------|
| `id`             | int    | maior que 0                             |
| `titulo`         | string | não vazio; espaços nas bordas removidos |
| `autor`          | string | não vazio; espaços nas bordas removidos |
| `ano_publicacao` | int    | maior que 0                             |
| `disponivel`     | bool   | disponibilidade para empréstimo         |

## Exemplos

**Listar todos os livros (200)**

```bash
curl -i http://127.0.0.1:8000/livros
```

```json
[
  {"id": 1, "titulo": "Dom Casmurro", "autor": "Machado de Assis", "ano_publicacao": 1899, "disponivel": true},
  {"id": 2, "titulo": "A Hora da Estrela", "autor": "Clarice Lispector", "ano_publicacao": 1977, "disponivel": false}
]
```

Resposta resumida. Com o acervo vazio, retorna `[]` com status 200.

**Buscar livro existente (200)**

```bash
curl -i http://127.0.0.1:8000/livros/1
```

```json
{"id": 1, "titulo": "Dom Casmurro", "autor": "Machado de Assis", "ano_publicacao": 1899, "disponivel": true}
```

**Livro inexistente (404)**

```bash
curl -i http://127.0.0.1:8000/livros/999
```

```json
{"detail": "Livro com id 999 não encontrado"}
```

**Id inválido: zero, negativo ou texto (422)**

```bash
curl -i http://127.0.0.1:8000/livros/0
```

```json
{"detail": [{"type": "greater_than", "loc": ["path", "livro_id"], "msg": "Input should be greater than 0", "input": "0", "ctx": {"gt": 0}}]}
```

```bash
curl -i http://127.0.0.1:8000/livros/abc
```

```json
{"detail": [{"type": "int_parsing", "loc": ["path", "livro_id"], "msg": "Input should be a valid integer, unable to parse string as an integer", "input": "abc"}]}
```

## Estrutura do projeto

```text
biblioteca/
├── main.py            # app FastAPI, router e handler que converte LivroNaoEncontradoError em 404
├── schemas.py         # modelo Pydantic Livro e validações
├── exceptions.py      # exceção de domínio LivroNaoEncontradoError (guarda o id buscado)
├── repository.py      # RepositorioLivros: único dono da coleção em memória
├── dependencies.py    # fornece o repositório via Depends (substituível nos testes)
└── routers/
    └── livros.py      # APIRouter com prefixo /livros e tag "Livros"
tests/
└── test_livros.py     # testes de rotas (TestClient) e de validação do modelo
requirements.txt
```

### Arquitetura

- **Rotas** recebem o repositório por injeção de dependência e nunca acessam a coleção diretamente.
- **Repositório** não conhece HTTP: quando não encontra um livro, lança `LivroNaoEncontradoError`.
- **API** (`main.py`) converte essa exceção em `404` com o corpo `{"detail": "Livro com id X não encontrado"}`.

## Testes

```bash
pytest -v
```

| Arquivo              | O que verifica |
|----------------------|----------------|
| `test_livros.py`     | Rotas e modelo: listagem completa e vazia (via `app.dependency_overrides`), acervo com pelo menos 5 livros, formato JSON e tipos dos campos, busca de cada livro do acervo (200), ids sem livro (404 com a mensagem esperada), ids inválidos como `0`, `-1`, `1.5` e `abc` (422); validações do `Livro` (campos vazios, só espaços, ausentes, tipos errados, `id` e `ano_publicacao` <= 0) |
| `test_repository.py` | Repositório e exceção: ids únicos no acervo, listagem que não expõe a coleção interna, `LivroNaoEncontradoError` com o id buscado e sem dependência de HTTP |
| `test_arquitetura.py`| Boas práticas: modelos de resposta e respostas 404/422 declarados no OpenAPI, `livro_id` como inteiro maior que zero, funções com parâmetros e retorno tipados, rotas sem acesso direto à coleção e repositório sem importar FastAPI |

## Licença

MIT. Consulte o arquivo [LICENSE](LICENSE).
