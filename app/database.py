from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Nome do arquivo local do banco SQLite
SQLALCHEMY_DATABASE_URL = "sqlite:///./atletas.db"

# Cria a engine de conexão. O "check_same_thread" é necessário apenas para o SQLite
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Cria a fábrica de sessões do banco de dados
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Classe base que usaremos para criar nossos modelos (tabelas) do banco de dados
Base = declarative_base()

# Função (dependência) que abre uma conexão por requisição e a fecha após o término
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
