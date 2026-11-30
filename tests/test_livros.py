from collections.abc import Iterator
from typing import Any

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from biblioteca.dependencies import obter_repositorio_livros
from biblioteca.main import app
from biblioteca.repository import ACERVO_INICIAL, RepositorioLivros
from biblioteca.schemas import Livro

LIVRO_VALIDO: dict[str, Any] = {
    "id": 1,
    "titulo": "Dom Casmurro",
    "autor": "Machado de Assis",
    "ano_publicacao": 1899,
    "disponivel": True,
}


@pytest.fixture
def cliente() -> Iterator[TestClient]:
    with TestClient(app) as cliente_teste:
        yield cliente_teste
    app.dependency_overrides.clear()


def test_listar_livros_retorna_todos_os_livros(cliente: TestClient) -> None:
    resposta = cliente.get("/livros")

    assert resposta.status_code == 200
    assert resposta.json() == [livro.model_dump() for livro in ACERVO_INICIAL]


def test_listar_livros_retorna_lista_vazia_quando_acervo_vazio(cliente: TestClient) -> None:
    app.dependency_overrides[obter_repositorio_livros] = lambda: RepositorioLivros([])

    resposta = cliente.get("/livros")

    assert resposta.status_code == 200
    assert resposta.json() == []


def test_buscar_livro_existente_retorna_dados_corretos(cliente: TestClient) -> None:
    resposta = cliente.get("/livros/1")

    assert resposta.status_code == 200
    assert resposta.json() == LIVRO_VALIDO


def test_buscar_livro_inexistente_retorna_404(cliente: TestClient) -> None:
    resposta = cliente.get("/livros/999")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": "Livro com id 999 não encontrado"}


@pytest.mark.parametrize("livro_id_invalido", ["0", "-1", "abc"])
def test_buscar_livro_com_id_invalido_retorna_422(cliente: TestClient, livro_id_invalido: str) -> None:
    resposta = cliente.get(f"/livros/{livro_id_invalido}")

    assert resposta.status_code == 422


def test_livro_valido_remove_espacos_das_bordas() -> None:
    livro = Livro(**{**LIVRO_VALIDO, "titulo": "  Dom Casmurro  "})

    assert livro.titulo == "Dom Casmurro"


@pytest.mark.parametrize(
    ("campo", "valor_invalido"),
    [
        ("titulo", ""),
        ("titulo", "   "),
        ("autor", ""),
        ("autor", "   "),
        ("id", 0),
        ("id", -5),
        ("ano_publicacao", 0),
        ("ano_publicacao", -1900),
    ],
)
def test_livro_rejeita_valores_invalidos(campo: str, valor_invalido: Any) -> None:
    with pytest.raises(ValidationError):
        Livro(**{**LIVRO_VALIDO, campo: valor_invalido})
