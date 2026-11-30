import pytest
from fastapi import HTTPException

from biblioteca.exceptions import LivroNaoEncontradoError
from biblioteca.repository import ACERVO_INICIAL, RepositorioLivros
from biblioteca.schemas import Livro


def test_acervo_inicial_tem_pelo_menos_cinco_livros() -> None:
    assert len(ACERVO_INICIAL) >= 5


def test_acervo_inicial_tem_ids_unicos() -> None:
    ids = [livro.id for livro in ACERVO_INICIAL]

    assert len(ids) == len(set(ids))


def test_acervo_inicial_contem_apenas_livros_validados() -> None:
    assert all(isinstance(livro, Livro) for livro in ACERVO_INICIAL)


def test_listar_todos_retorna_o_acervo_inicial() -> None:
    assert RepositorioLivros().listar_todos() == list(ACERVO_INICIAL)


def test_listar_todos_retorna_lista_vazia_sem_livros() -> None:
    assert RepositorioLivros([]).listar_todos() == []


def test_listar_todos_nao_expoe_a_colecao_interna() -> None:
    repositorio = RepositorioLivros()

    repositorio.listar_todos().clear()

    assert repositorio.listar_todos() == list(ACERVO_INICIAL)


def test_buscar_por_id_retorna_o_livro_correspondente() -> None:
    livro = RepositorioLivros().buscar_por_id(3)

    assert livro.titulo == "Vidas Secas"


def test_buscar_por_id_inexistente_lanca_excecao_de_dominio() -> None:
    with pytest.raises(LivroNaoEncontradoError) as erro:
        RepositorioLivros().buscar_por_id(999)

    assert erro.value.livro_id == 999
    assert str(erro.value) == "Livro com id 999 não encontrado"


def test_excecao_de_dominio_nao_depende_de_http() -> None:
    assert not issubclass(LivroNaoEncontradoError, HTTPException)
