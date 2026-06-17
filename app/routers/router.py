from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.main import BusinessException
from app.core.config import get_db
from app.repositories.repository import ClienteRepository, ProfissionalRepository, ServicoRepository, AgendamentoRepository
from app.schemas.schema import (
    ClienteCreate, ClienteResponse, 
    ProfissionalCreate, ProfissionalResponse, 
    ServicoCreate, ServicoResponse, 
    AgendamentoCreate, AgendamentoResponse, StatusUpdate
)
from app.services.service import AgendaMaxService

router = APIRouter()

# Função auxiliar para injetar o Service com todas as suas dependências amarradas
def get_agenda_service(db: Session = Depends(get_db)) -> AgendaMaxService:
    return AgendaMaxService(
        cliente_repo=ClienteRepository(db),
        profissional_repo=ProfissionalRepository(db),
        servico_repo=ServicoRepository(db),
        agendamento_repo=AgendamentoRepository(db)
    )

# --- ROTAS DE CLIENTE ---
@router.post("/clientes", response_model=ClienteResponse, status_code=status.HTTP_201_CREATED, tags=["Clientes"])
def criar_cliente(cliente: ClienteCreate, service: AgendaMaxService = Depends(get_agenda_service)):
    return service.cadastrar_cliente(cliente)

# --- ROTAS DE PROFISSIONAL ---
@router.post("/profissionais", response_model=ProfissionalResponse, status_code=status.HTTP_201_CREATED, tags=["Profissionais"])
def criar_profissional(profissional: ProfissionalCreate, service: AgendaMaxService = Depends(get_agenda_service)):
    return service.cadastrar_profissional(profissional)

# --- ROTAS DE SERVIÇO ---
@router.post("/servicos", response_model=ServicoResponse, status_code=status.HTTP_201_CREATED, tags=["Serviços"])
def criar_servico(servico: ServicoCreate, service: AgendaMaxService = Depends(get_agenda_service)):
    return service.cadastrar_servico(servico)

# --- ROTAS DE AGENDAMENTO ---
@router.post("/agendamentos", response_model=AgendamentoResponse, status_code=status.HTTP_201_CREATED, tags=["Agendamentos"])
def criar_agendamento(agendamento: AgendamentoCreate, service: AgendaMaxService = Depends(get_agenda_service)):
    return service.agendar_atendimento(agendamento)

@router.patch("/agendamentos/{agendamento_id}/status", response_model=AgendamentoResponse, tags=["Agendamentos"])
def atualizar_status(agendamento_id: int, dados: StatusUpdate, service: AgendaMaxService = Depends(get_agenda_service)):
    return service.alterar_status_agendamento(agendamento_id, dados.status)