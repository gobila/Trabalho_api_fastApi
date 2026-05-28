from pydantic import BaseModel, Field

# Dados necessários para cadastrar um atleta
class AtletaCreate(BaseModel):
    nome: str
    idade: int = Field(..., ge=0, description="Idade do atleta")
    peso: float = Field(..., ge=0, description="Peso em kg")
    altura: float = Field(..., ge=0, description="Altura em metros")
    objetivo: str = Field(..., min_length=2, description="Objetivo do atleta")

# Resposta que a API enviará após cadastrar
class AtletaResponse(AtletaCreate):
    id: int

    class Config:
        from_attributes = True
