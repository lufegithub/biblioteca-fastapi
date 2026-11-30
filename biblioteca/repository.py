from collections.abc import Iterable

from biblioteca.exceptions import LivroNaoEncontradoError
from biblioteca.schemas import Livro

# Acervo inicial em memória (não há banco de dados nesta atividade).
# Usamos tupla para que esses dados de exemplo não sejam alterados por engano.
# Criar cada item como Livro faz o Pydantic validar os dados já na carga.
ACERVO_INICIAL: tuple[Livro, ...] = (
    Livro(id=1, titulo="Dom Casmurro", autor="Machado de Assis", ano_publicacao=1899, disponivel=True),
    Livro(id=2, titulo="A Hora da Estrela", autor="Clarice Lispector", ano_publicacao=1977, disponivel=False),
    Livro(id=3, titulo="Vidas Secas", autor="Graciliano Ramos", ano_publicacao=1938, disponivel=True),
    Livro(id=4, titulo="Cem Anos de Solidão", autor="Gabriel García Márquez", ano_publicacao=1967, disponivel=False),
    Livro(id=5, titulo="Ponciá Vicêncio", autor="Conceição Evaristo", ano_publicacao=2003, disponivel=True),
    Livro(id=6, titulo="Capitães da Areia", autor="Jorge Amado", ano_publicacao=1937, disponivel=True),
    Livro(id=7, titulo="Pedro Páramo", autor="Juan Rulfo", ano_publicacao=1955, disponivel=False),
)


class RepositorioLivros:
    """Único ponto de acesso à coleção de livros.

    As rotas nunca mexem na coleção diretamente: sempre passam por este
    repositório. Assim, se um dia os dados forem para um banco, só esta
    classe precisa mudar.
    """

    def __init__(self, livros: Iterable[Livro] = ACERVO_INICIAL) -> None:
        # Receber os livros por parâmetro permite criar repositórios com outros
        # dados nos testes (por exemplo, um acervo vazio).
        # O dicionário indexado pelo id deixa a busca por id direta (O(1)),
        # sem precisar percorrer a lista inteira.
        self._livros: dict[int, Livro] = {livro.id: livro for livro in livros}

    def listar_todos(self) -> list[Livro]:
        # Retorna uma lista nova para que quem chama não altere a coleção interna.
        # Se o acervo estiver vazio, o resultado é simplesmente [].
        return list(self._livros.values())

    def buscar_por_id(self, livro_id: int) -> Livro:
        livro = self._livros.get(livro_id)
        if livro is None:
            # Lança uma exceção de domínio em vez de HTTPException, para que o
            # repositório não dependa do FastAPI. A conversão para 404 fica em main.py.
            raise LivroNaoEncontradoError(livro_id)
        return livro
