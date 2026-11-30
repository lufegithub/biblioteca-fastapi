class LivroNaoEncontradoError(Exception):
    """Exceção de domínio lançada quando não existe livro com o id informado.

    Ela não sabe nada de HTTP de propósito: o repositório apenas sinaliza o
    problema, e quem decide transformá-lo em resposta 404 é a camada da API
    (veja o handler em main.py).
    """

    def __init__(self, livro_id: int) -> None:
        # Guarda o id buscado para que o handler monte a mensagem de erro.
        self.livro_id = livro_id
        super().__init__(f"Livro com id {livro_id} não encontrado")
