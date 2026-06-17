from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import enum
from app.core.config import Base

# Enumeração para controlar a Máquina de Estados do Agendamento
class StatusAgendamento(str, enum.Enum):
    AGENDADO = "AGENDADO"
    CONFIRMADO = "CONFIRMADO"
    EM_ATENDIMENTO = "EM_ATENDIMENTO"
    CONCLUIDO = "CONCLUIDO"
    CANCELADO = "CANCELADO"

class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    telefone = Column(String, nullable=True)

    # Relacionamento: Um cliente pode ter muitos agendamentos
    agendamentos = relationship("Agendamento", back_populates="cliente")

class Profissional(Base):
    __tablename__ = "profissionais"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    especialidade = Column(String, nullable=False)  # Ex: 'Cabelo', 'Barba', 'Unhas'

    # Relacionamento: Um profissional pode ter muitos agendamentos
    agendamentos = relationship("Agendamento", back_populates="profissional")

class Servico(Base):
    __tablename__ = "servicos"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, nullable=False)
    preco = Column(Float, nullable=False)
    duracao_minutos = Column(Integer, nullable=False)
    categoria = Column(String, nullable=False)  # Ex: 'Cabelo', 'Barba', 'Unhas'

    # Relacionamento: Um serviço pode estar em muitos agendamentos
    agendamentos = relationship("Agendamento", back_populates="servico")

class Agendamento(Base):
    __tablename__ = "agendamentos"

    id = Column(Integer, primary_key=True, index=True)
    cliente_id = Column(Integer, ForeignKey("clientes.id"), nullable=False)
    profissional_id = Column(Integer, ForeignKey("profissionais.id"), nullable=False)
    servico_id = Column(Integer, ForeignKey("servicos.id"), nullable=False)
    data_hora = Column(DateTime, nullable=False)
    status = Column(String, default=StatusAgendamento.AGENDADO.value, nullable=False)

    # Propriedades de relacionamento para carregar os objetos vinculados
    cliente = relationship("Cliente", back_populates="agendamentos")
    profissional = relationship("Profissional", back_populates="agendamentos")
    servico = relationship("Servico", back_populates="agendamentos")