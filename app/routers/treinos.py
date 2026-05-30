import logging
from fastapi import APIRouter, Depends, status, HTTPException, Header 
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.treinos import Treino as TreinoModel
from app.models.atletas import Atleta as AtletaModel
from app.schemas.treinos import TreinoCreate, TreinoResponse, TreinoIARequest
from app.services.ia import gerar_treino_com_ia 

logger = logging.getLogger("app.routers.treinos")

router = APIRouter(
    prefix="/treinos",
    tags=["Treinos"]
)

@router.get("/", response_model=list[TreinoResponse])
def listar_treinos(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    logger.debug("Treinos.listar_treinos - start - skip=%d, limit=%d", skip, limit)
    treinos = db.query(TreinoModel).offset(skip).limit(limit).all()
    logger.info("Treinos.listar_treinos - Total de treinos retornados: %d", len(treinos))
    return treinos

@router.post("/", response_model=TreinoResponse, status_code=status.HTTP_201_CREATED)
def cadastrar_treino(treino: TreinoCreate, db: Session = Depends(get_db)):
    logger.info("Treinos.cadastrar_treino - start - treino '%s' , atleta ID %d", treino.nome, treino.atleta_id)
    # 1. Validação: O atleta_id passado existe no banco?
    atleta_existe = db.query(AtletaModel).filter(AtletaModel.id == treino.atleta_id).first()
    if not atleta_existe:
        logger.warning("Treinos.cadastrar_treino - error - Atleta ID %d não existe no banco.", treino.atleta_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com ID {treino.atleta_id} não cadastrado."
        )

    # 2. Instancia e salva o treino no banco
    db_treino = TreinoModel(**treino.model_dump())
    db.add(db_treino)
    db.commit()
    db.refresh(db_treino)
    
    logger.info("Treino.cadastrar_treino - success - treino '%s'  atleta ID %d. Treino ID : %d", db_treino.nome, db_treino.atleta_id, db_treino.id)
    return db_treino

@router.post("/gerar-com-ia/", response_model=TreinoResponse, status_code=status.HTTP_201_CREATED)
def criar_treino_com_ia(
    dados: TreinoIARequest, 
    x_ai_provider: str = Header(..., description="Provedor: gemini, openai, groq ou qwen"),
    db: Session = Depends(get_db)
):
    logger.info("Treinos.criar_treino_com_ia - start - Geração de treino com IA atleta ID %d usando provedor '%s'", dados.atleta_id, x_ai_provider)
    # 1. Verifica se o atleta realmente existe no banco
    atleta = db.query(AtletaModel).filter(AtletaModel.id == dados.atleta_id).first()
    if not atleta:
        logger.warning("Treinos.criar_treino_com_ia - error - Falha ao gerar treino: Atleta ID %d não cadastrado.", dados.atleta_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Atleta com ID {dados.atleta_id} não cadastrado."
        )

    # 2. Monta o prompt
    prompt = f"""
    Crie um treino personalizado de musculação/condicionamento para o seguinte aluno:
    - Nome: {atleta.nome}
    - Idade: {atleta.idade} anos
    - Peso: {atleta.peso} kg
    - Altura: {atleta.altura} m
    - Objetivo: {atleta.objetivo}
    - Foco do treino de hoje: {dados.foco_treino}
    
    Por favor, retorne uma lista de exercícios com séries, repetições e breves dicas de execução. 
    Seja direto e formate em tópicos amigáveis (Markdown). Retorne apenas o treino.
    """

    # 3. Chama o serviço de IA (passando apenas provider e prompt)
    try:
        logger.info("Treinos.criar_treino_com_ia - Chamando API do provedor de IA '%s' para gerar treino...", x_ai_provider)
        descricao_gerada = gerar_treino_com_ia(
            provider=x_ai_provider,
            prompt=prompt
        )
        logger.info("Treinos.criar_treino_com_ia - Treino gerado com sucesso pelo provedor '%s'", x_ai_provider)
    except ValueError as ve:
        logger.warning("Treinos.criar_treino_com_ia - error- Erro de validação ou configuração no provedor '%s': %s", x_ai_provider, str(ve))
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.exception("Treinos.criar_treino_com_ia - error -Erro crítico de comunicação ou execução no provedor de IA '%s': %s", x_ai_provider, str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Falha na comunicação com o serviço de IA: {str(e)}"
        )

    # 4. Salva o treino gerado no banco de dados do atleta
    db_treino = TreinoModel(
        nome=f"Treino de {dados.foco_treino} ({x_ai_provider.upper()})",
        descricao=descricao_gerada,
        atleta_id=atleta.id
    )
    
    db.add(db_treino)
    db.commit()
    db.refresh(db_treino)
    
    logger.info("Treinos.criar_treino_com_ia - success -Treino gerado. ID do Treino: %d, Atleta: %d", db_treino.id, atleta.id)
    return db_treino

