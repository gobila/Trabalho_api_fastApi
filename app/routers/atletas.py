import logging
from fastapi import HTTPException
from app.schemas.treinos import TreinoResponse
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.atletas import Atleta as AtletaModel
from app.schemas.atletas import AtletaCreate, AtletaResponse

logger = logging.getLogger("app.routers.atletas")

router = APIRouter(
    prefix="/atletas",
    tags=["Atletas"]
)

@router.get("/", response_model=list[AtletaResponse])
def listar_atletas(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.debug("AtletasService.listar_atletas - start - Listando atletas com paginação: skip=%d, limit=%d", skip, limit)
    # 1. Realiza a busca no banco de dados usando o SQLAlchemy
    # Adicionamos "offset" (pular) e "limit" (limitar) para permitir paginação simples
    atletas = db.query(AtletaModel).offset(skip).limit(limit).all()
    logger.info("AtletasService.listar_atletas - end - Total de atletas retornados: %d", len(atletas))
    
    # 2. Retorna a lista de atletas encontrados (o FastAPI valida e formata com AtletaResponse)
    return atletas

@router.post("/", response_model=AtletaResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_atleta(atleta: AtletaCreate, db: Session = Depends(get_db)):
    logger.info("AtletasService.cadastrar_atleta - start - Tentativa de cadastrar atleta com nome '%s'", atleta.nome)
    # 1. Instanciamos o Modelo do SQLAlchemy com os dados que recebemos do Pydantic (validados)
    db_atleta = AtletaModel(**atleta.model_dump())
    
    # 2. Adicionamos no banco de dados
    db.add(db_atleta)
    db.commit()
    db.refresh(db_atleta)  # Atualiza a instância com o ID gerado pelo banco
    
    logger.info("AtletasService.cadastrar_atleta - end - Atleta '%s' cadastrado com sucesso. ID: %d", db_atleta.nome, db_atleta.id)
    # 3. Retornamos o objeto adicionado (o FastAPI converterá para AtletaResponse automaticamente)
    return db_atleta

@router.get("/{atleta_id}/treinos", response_model=list[TreinoResponse])
def listar_treinos_do_atleta(atleta_id: int, db: Session = Depends(get_db)):
    logger.info("AtletasService.listar_treinos_do_atleta - start - Atleta ID: %d", atleta_id)
    # 1. Verifica se o atleta existe
    atleta = db.query(AtletaModel).filter(AtletaModel.id == atleta_id).first()
    if not atleta:
        logger.warning("AtletasService.listar_treinos_do_atleta - error - Atleta ID %d não encontrado.", atleta_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com ID {atleta_id} não encontrado."
        )
    
    treinos = atleta.treinos
    logger.info("AtletasService.listar_treinos_do_atleta - end - Retornando %d treinos para o atleta ID %d", len(treinos), atleta_id)
    # 2. Retorna todos os treinos que possuem a chave estrangeira desse atleta
    return treinos