from typing import Annotated, Any

from fastapi import APIRouter, Depends, Path, status

from biblioteca.dependencies import obter_repositorio_livros
from biblioteca.repository import RepositorioLivros
from biblioteca.schemas import Livro

# Agrupa as rotas de livros sob o prefixo /livros; a tag organiza o Swagger (/docs).
router = APIRouter(prefix="/livros", tags=["Livros"])

# Alias para não repetir Depends(...) em cada rota que precisa do repositório.
RepositorioDependencia = Annotated[RepositorioLivros, Depends(obter_repositorio_livros)]

# Documenta no Swagger o formato da resposta 404 gerada pelo handler em main.py.
RESPOSTA_NAO_ENCONTRADO: dict[str, Any] = {
    "description": "Livro não encontrado",
    "content": {"application/json": {"example": {"detail": "Livro com id 999 não encontrado"}}},
}


# response_model define e valida o formato da resposta (uma lista de Livro).
@router.get(
    "",
    response_model=list[Livro],
    status_code=status.HTTP_200_OK,
    responses={status.HTTP_200_OK: {"description": "Lista de livros do acervo (vazia se não houver livros)"}},
)
def listar_livros(repositorio: RepositorioDependencia) -> list[Livro]:
    """Retorna todos os livros do acervo, ou [] se ele estiver vazio."""
    return repositorio.listar_todos()


@router.get(
    "/{livro_id}",
    response_model=Livro,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_200_OK: {"description": "Livro encontrado"},
        status.HTTP_404_NOT_FOUND: RESPOSTA_NAO_ENCONTRADO,
        status.HTTP_422_UNPROCESSABLE_CONTENT: {"description": "Id inválido: deve ser um inteiro maior que zero"},
    },
)
def buscar_livro(
    repositorio: RepositorioDependencia,
    # O tipo int faz o FastAPI recusar texto (ex.: "abc") e Path(gt=0) recusa
    # zero e negativos. Nos dois casos ele responde 422 antes de chamar a função.
    livro_id: Annotated[int, Path(gt=0, description="Identificador do livro")],
) -> Livro:
    """Retorna o livro com o id informado.

    Se ele não existir, o repositório lança LivroNaoEncontradoError, que vira
    404 no handler de main.py. Por isso não há try/except aqui.
    """
    return repositorio.buscar_por_id(livro_id)
