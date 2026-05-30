from fastapi import FastAPI
from app.logging_config import setup_logging
from app.middleware import LoggingMiddleware
from app.database import engine, Base
from app.routers import atletas, treinos
from app.models.treinos import Treino

# Inicializa as configurações de log
setup_logging()

# Cria todas as tabelas no banco de dados (caso elas ainda não existam)
Base.metadata.create_all(bind=engine)

# Criamos a instância da aplicação FastAPI
app = FastAPI(title="Acompanhamento de Treinos")

# Adiciona o middleware de logs de monitoramento
app.add_middleware(LoggingMiddleware)

# Registra as rotas de atletas
app.include_router(atletas.router)
app.include_router(treinos.router)