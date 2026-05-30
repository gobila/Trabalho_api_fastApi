import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.models.atletas import Atleta as AtletaModel
from app.models.treinos import Treino as TreinoModel
from main import app

# Em-memória SQLite para isolar os testes do banco de dados real
TEST_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    TEST_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """
    Cria as tabelas no banco de dados em memória antes do teste,
    fornece uma sessão ativa e limpa o banco após o teste.
    """
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """
    Sobrescreve a dependência get_db da aplicação FastAPI para usar a sessão de testes.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture(scope="function")
def test_atleta(db_session):
    """
    Fixture auxiliar que cria um atleta de teste no banco de dados.
    """
    atleta = AtletaModel(
        nome="Lucas Silva",
        idade=25,
        peso=78.5,
        altura=1.80,
        objetivo="Hipertrofia"
    )
    db_session.add(atleta)
    db_session.commit()
    db_session.refresh(atleta)
    return atleta
