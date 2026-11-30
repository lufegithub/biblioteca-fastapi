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


def test_acervo_padrao_tem_pelo_menos_cinco_livros(cliente: TestClient) -> None:
    resposta = cliente.get("/livros")

    assert len(resposta.json()) >= 5


def test_listar_livros_retorna_lista_json(cliente: TestClient) -> None:
    resposta = cliente.get("/livros")

    assert resposta.headers["content-type"] == "application/json"
    assert isinstance(resposta.json(), list)


def test_listar_livros_retorna_campos_com_tipos_corretos(cliente: TestClient) -> None:
    resposta = cliente.get("/livros")

    for livro in resposta.json():
        assert set(livro) == {"id", "titulo", "autor", "ano_publicacao", "disponivel"}
        assert isinstance(livro["id"], int) and livro["id"] > 0
        assert isinstance(livro["titulo"], str) and livro["titulo"]
        assert isinstance(livro["autor"], str) and livro["autor"]
        assert isinstance(livro["ano_publicacao"], int) and livro["ano_publicacao"] > 0
        assert isinstance(livro["disponivel"], bool)


@pytest.mark.parametrize("livro", ACERVO_INICIAL, ids=lambda livro: f"id={livro.id}")
def test_buscar_cada_livro_do_acervo_retorna_200(cliente: TestClient, livro: Livro) -> None:
    resposta = cliente.get(f"/livros/{livro.id}")

    assert resposta.status_code == 200
    assert resposta.json() == livro.model_dump()


@pytest.mark.parametrize("livro_id_inexistente", [8, 1000, 10**9])
def test_buscar_id_valido_sem_livro_retorna_404(cliente: TestClient, livro_id_inexistente: int) -> None:
    resposta = cliente.get(f"/livros/{livro_id_inexistente}")

    assert resposta.status_code == 404
    assert resposta.json() == {"detail": f"Livro com id {livro_id_inexistente} não encontrado"}


@pytest.mark.parametrize("livro_id_invalido", ["-100", "1.5", "um", "1abc"])
def test_buscar_livro_com_outros_ids_invalidos_retorna_422(cliente: TestClient, livro_id_invalido: str) -> None:
    resposta = cliente.get(f"/livros/{livro_id_invalido}")

    assert resposta.status_code == 422


@pytest.mark.parametrize("livro_id_invalido", ["0", "-1", "abc"])
def test_erro_422_aponta_o_parametro_livro_id(cliente: TestClient, livro_id_invalido: str) -> None:
    resposta = cliente.get(f"/livros/{livro_id_invalido}")

    erros = resposta.json()["detail"]
    assert erros[0]["loc"] == ["path", "livro_id"]


def test_404_e_gerado_a_partir_do_repositorio_injetado(cliente: TestClient) -> None:
    livro_unico = Livro(**{**LIVRO_VALIDO, "id": 42})
    app.dependency_overrides[obter_repositorio_livros] = lambda: RepositorioLivros([livro_unico])

    assert cliente.get("/livros/42").status_code == 200
    assert cliente.get("/livros/1").status_code == 404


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


@pytest.mark.parametrize("campo_ausente", ["id", "titulo", "autor", "ano_publicacao", "disponivel"])
def test_livro_exige_todos_os_campos(campo_ausente: str) -> None:
    dados = {campo: valor for campo, valor in LIVRO_VALIDO.items() if campo != campo_ausente}

    with pytest.raises(ValidationError):
        Livro(**dados)


@pytest.mark.parametrize(
    ("campo", "valor_de_tipo_errado"),
    [
        ("id", "abc"),
        ("titulo", None),
        ("autor", None),
        ("ano_publicacao", "mil"),
        ("disponivel", "talvez"),
    ],
)
def test_livro_rejeita_tipos_errados(campo: str, valor_de_tipo_errado: Any) -> None:
    with pytest.raises(ValidationError):
        Livro(**{**LIVRO_VALIDO, campo: valor_de_tipo_errado})
