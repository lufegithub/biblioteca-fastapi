from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from biblioteca.exceptions import LivroNaoEncontradoError
from biblioteca.routers import livros

# Ponto de entrada da aplicação: cria o app e junta as peças (rotas e handlers).
app = FastAPI(title="API da Biblioteca", version="1.0.0")
app.include_router(livros.router)


# Converte a exceção de domínio em HTTP 404. Fica na camada da API porque é ela
# que conhece HTTP; o repositório só sabe que o livro não existe.
# Registrar o handler aqui vale para qualquer rota que lance essa exceção.
@app.exception_handler(LivroNaoEncontradoError)
async def tratar_livro_nao_encontrado(request: Request, erro: LivroNaoEncontradoError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        # Usa a chave "detail" para seguir o mesmo formato dos erros do FastAPI.
        content={"detail": f"Livro com id {erro.livro_id} não encontrado"},
    )
