from fastapi import HTTPException
from app.schemas.treinos import TreinoResponse
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.atletas import Atleta as AtletaModel
from app.schemas.atletas import AtletaCreate, AtletaResponse

router = APIRouter(
    prefix="/atletas",
    tags=["Atletas"]
)

@router.get("/", response_model=list[AtletaResponse])
def listar_atletas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    # 1. Realiza a busca no banco de dados usando o SQLAlchemy
    # Adicionamos "offset" (pular) e "limit" (limitar) para permitir paginação simples
    atletas = db.query(AtletaModel).offset(skip).limit(limit).all()
    
    # 2. Retorna a lista de atletas encontrados (o FastAPI valida e formata com AtletaResponse)
    return atletas

@router.post("/", response_model=AtletaResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_atleta(atleta: AtletaCreate, db: Session = Depends(get_db)):
    # 1. Instanciamos o Modelo do SQLAlchemy com os dados que recebemos do Pydantic (validados)
    db_atleta = AtletaModel(**atleta.model_dump())
    
    # 2. Adicionamos no banco de dados
    db.add(db_atleta)
    db.commit()
    db.refresh(db_atleta)  # Atualiza a instância com o ID gerado pelo banco
    
    # 3. Retornamos o objeto adicionado (o FastAPI converterá para AtletaResponse automaticamente)
    return db_atleta

@router.get("/{atleta_id}/treinos", response_model=list[TreinoResponse])
def listar_treinos_do_atleta(atleta_id: int, db: Session = Depends(get_db)):
    # 1. Verifica se o atleta existe
    atleta = db.query(AtletaModel).filter(AtletaModel.id == atleta_id).first()
    if not atleta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com ID {atleta_id} não encontrado."
        )
    
    # 2. Retorna todos os treinos que possuem a chave estrangeira desse atleta
    return atleta.treinos