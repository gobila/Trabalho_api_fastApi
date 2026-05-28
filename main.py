from fastapi import FastAPI
from app.database import engine, Base
from app.routers import atletas, treinos
from app.models.treinos import Treino

# Cria todas as tabelas no banco de dados (caso elas ainda não existam)
Base.metadata.create_all(bind=engine)
# Criamos a instância da aplicação FastAPI
app = FastAPI(title="Acompanhamento de Treinos")

# Registra as rotas de atletas
app.include_router(atletas.router)
app.include_router(treinos.router)