from biblioteca.repository import RepositorioLivros

# Uma única instância compartilhada por todas as requisições, pois os dados
# ficam em memória e precisam ser os mesmos em toda chamada.
repositorio_livros = RepositorioLivros()


def obter_repositorio_livros() -> RepositorioLivros:
    """Fornece o repositório às rotas via Depends.

    Usar uma dependência (em vez de importar o repositório direto nas rotas)
    permite trocá-lo nos testes com app.dependency_overrides, por exemplo
    para simular um acervo vazio.
    """
    return repositorio_livros
