from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base

class Treino(Base):
    __tablename__ = "treinos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)          # Ex: "Treino A - Superiores"
    descricao = Column(String, nullable=True)      # Ex: "Foco em hipertrofia de peito e tríceps"
    data_criacao = Column(DateTime, default=datetime.utcnow)
    
    # Chave Estrangeira que conecta o treino a um atleta
    atleta_id = Column(Integer, ForeignKey("atletas.id"), nullable=False)

    # Cria uma relação virtual para carregar o atleta associado a esse treino
    atleta = relationship("Atleta", back_populates="treinos")
