from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# Dados de entrada
class TreinoCreate(BaseModel):
    nome: str = Field(..., min_length=2, description="Nome do treino")
    descricao: Optional[str] = Field(None, description="Descrição do treino")
    atleta_id: int = Field(..., description="ID do atleta proprietário do treino")

class TreinoIARequest(BaseModel):
    atleta_id: int = Field(..., description="ID do atleta")
    foco_treino: str = Field(..., min_length=2, description="Foco do treino, ex: Pernas, Cardio")

# Dados de saída
class TreinoResponse(TreinoCreate):
    id: int
    data_criacao: datetime

    class Config:
        from_attributes = True
