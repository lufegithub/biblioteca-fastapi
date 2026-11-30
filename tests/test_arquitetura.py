"""Verifica as boas práticas exigidas: modelos de resposta, tipagem e separação de camadas."""

import ast
import inspect
from pathlib import Path
from typing import Any

import pytest

from biblioteca import dependencies, exceptions, main, repository
from biblioteca.main import app
from biblioteca.routers import livros

PASTA_BIBLIOTECA = Path(repository.__file__).parent


@pytest.fixture(scope="module")
def openapi() -> dict[str, Any]:
    return app.openapi()


def test_listagem_declara_lista_de_livro_como_resposta(openapi: dict[str, Any]) -> None:
    schema = openapi["paths"]["/livros"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]

    assert schema["type"] == "array"
    assert schema["items"]["$ref"] == "#/components/schemas/Livro"


def test_busca_por_id_declara_livro_como_resposta(openapi: dict[str, Any]) -> None:
    schema = openapi["paths"]["/livros/{livro_id}"]["get"]["responses"]["200"]["content"]["application/json"]["schema"]

    assert schema["$ref"] == "#/components/schemas/Livro"


def test_busca_por_id_documenta_respostas_404_e_422(openapi: dict[str, Any]) -> None:
    respostas = openapi["paths"]["/livros/{livro_id}"]["get"]["responses"]

    assert {"200", "404", "422"} <= set(respostas)


def test_parametro_livro_id_e_inteiro_maior_que_zero(openapi: dict[str, Any]) -> None:
    parametro = openapi["paths"]["/livros/{livro_id}"]["get"]["parameters"][0]

    assert parametro["name"] == "livro_id"
    assert parametro["schema"]["type"] == "integer"
    assert parametro["schema"]["exclusiveMinimum"] == 0


@pytest.mark.parametrize(
    "funcao",
    [
        livros.listar_livros,
        livros.buscar_livro,
        dependencies.obter_repositorio_livros,
        main.tratar_livro_nao_encontrado,
        repository.RepositorioLivros.__init__,
        repository.RepositorioLivros.listar_todos,
        repository.RepositorioLivros.buscar_por_id,
        exceptions.LivroNaoEncontradoError.__init__,
    ],
    ids=lambda funcao: funcao.__qualname__,
)
def test_funcoes_tem_parametros_e_retorno_tipados(funcao: Any) -> None:
    assinatura = inspect.signature(funcao)

    assert assinatura.return_annotation is not inspect.Signature.empty
    for nome, parametro in assinatura.parameters.items():
        if nome != "self":
            assert parametro.annotation is not inspect.Parameter.empty, nome


def importacoes(caminho: Path) -> set[str]:
    """Retorna os módulos e nomes importados por um arquivo (ignora comentários)."""
    arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    nomes: set[str] = set()
    for no in ast.walk(arvore):
        if isinstance(no, ast.Import):
            nomes.update(alias.name for alias in no.names)
        elif isinstance(no, ast.ImportFrom):
            nomes.add(no.module or "")
            nomes.update(alias.name for alias in no.names)
    return nomes


def test_rotas_nao_acessam_a_colecao_diretamente() -> None:
    importados = importacoes(PASTA_BIBLIOTECA / "routers" / "livros.py")

    assert "ACERVO_INICIAL" not in importados
    assert "repositorio_livros" not in importados


def test_repositorio_nao_conhece_http() -> None:
    importados = importacoes(PASTA_BIBLIOTECA / "repository.py")

    assert not any(nome.startswith(("fastapi", "starlette")) for nome in importados)
