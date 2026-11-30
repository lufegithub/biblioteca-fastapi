from pydantic import BaseModel, ConfigDict, Field


class Livro(BaseModel):
    """Representa um livro do acervo. Usado tanto para validar os dados quanto como modelo de resposta das rotas."""

    # Remove espaços nas bordas dos textos antes de validar. Assim, um título
    # como "   " vira "" e é recusado pelo min_length=1 logo abaixo.
    model_config = ConfigDict(str_strip_whitespace=True)

    # gt=0 garante que o id e o ano sejam maiores que zero.
    id: int = Field(gt=0)
    # min_length=1 impede título e autor vazios.
    titulo: str = Field(min_length=1)
    autor: str = Field(min_length=1)
    ano_publicacao: int = Field(gt=0)
    # Indica se o livro está disponível para empréstimo.
    disponivel: bool
