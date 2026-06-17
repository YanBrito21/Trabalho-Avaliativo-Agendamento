from pydantic import BaseModel, EmailStr, Field, field_validator
from datetime import datetime
from enum import Enum

# --- ENUM DE STATUS ---
class StatusAgendamento(str, Enum):
    AGENDADO = "Agendado"
    CONCLUIDO = "Concluido"
    CANCELADO = "Cancelado"

# --- SCHEMAS DE CLIENTE ---
class ClienteCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    telefone: str = Field(..., min_length=8, max_length=20)

class ClienteResponse(BaseModel):
    id: int
    nome: str
    email: str
    telefone: str

    class Config:
        from_attributes = True

# --- SCHEMAS DE PROFISSIONAL ---
class ProfissionalCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    especialidade: str = Field(..., min_length=2, max_length=100)

class ProfissionalResponse(BaseModel):
    id: int
    nome: str
    especialidade: str

    class Config:
        from_attributes = True

# --- SCHEMAS DE SERVIÇO ---
class ServicoCreate(BaseModel):
    nome: str = Field(..., min_length=2, max_length=100)
    preco: float = Field(..., gt=0, description="O preço deve ser maior que zero")
    duracao_minutos: int = Field(..., gt=0, description="A duração deve ser em minutos positivos")
    categoria: str = Field(..., min_length=2, max_length=50)

class ServicoResponse(BaseModel):
    id: int
    nome: str
    preco: float
    duracao_minutos: int
    categoria: str

    class Config:
        from_attributes = True

# --- SCHEMAS DE AGENDAMENTO ---
class AgendamentoCreate(BaseModel):
    cliente_id: int
    profissional_id: int
    servico_id: int
    data_hora: datetime

    # Validação da regra de negócio: Horário de atendimento do salão (ex: 08:00 às 19:00)
    @field_validator('data_hora')
    @classmethod
    def validar_horario_funcionamento(cls, v: datetime) -> datetime:
        if v.hour < 8 or v.hour >= 19:
            raise ValueError("Os agendamentos só podem ser feitos no horário de funcionamento (das 08:00 às 19:00).")
        return v

class AgendamentoResponse(BaseModel):
    id: int
    cliente_id: int
    profissional_id: int
    servico_id: int
    data_hora: datetime
    status: str

    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    status: StatusAgendamento