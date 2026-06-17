from fastapi import HTTPException, status
from app.repositories.repository import ClienteRepository, ProfissionalRepository, ServicoRepository, AgendamentoRepository
from app.schemas.schema import ClienteCreate, ProfissionalCreate, ServicoCreate, AgendamentoCreate
from app.models.models import StatusAgendamento
from app.exceptions import BusinessException

class AgendaMaxService:
    def __init__(
        self, 
        cliente_repo: ClienteRepository, 
        profissional_repo: ProfissionalRepository, 
        servico_repo: ServicoRepository, 
        agendamento_repo: AgendamentoRepository
    ):
        self.cliente_repo = cliente_repo
        self.profissional_repo = profissional_repo
        self.servico_repo = servico_repo
        self.agendamento_repo = agendamento_repo

    # --- LÓGICA DE CLIENTE ---
    def cadastrar_cliente(self, cliente: ClienteCreate):
        if self.cliente_repo.get_by_email(cliente.email):
            raise BusinessException(
                error_code="EMAIL_ALREADY_EXISTS",
                message="Já existe um cliente cadastrado com este e-mail.",
                details={
                    "conflicting_email": cliente.email,
                    "field": "email"
                }
            )
        return self.cliente_repo.create(cliente)

    # --- LÓGICA DE PROFISSIONAL ---
    def cadastrar_profissional(self, profissional: ProfissionalCreate):
        return self.profissional_repo.create(profissional)

    # --- LÓGICA DE SERVIÇO ---
    def cadastrar_servico(self, servico: ServicoCreate):
        return self.servico_repo.create(servico)

    # --- LÓGICA DE AGENDAMENTO (CORE) ---
    def agendar_atendimento(self, agendamento: AgendamentoCreate):
        # 1. Verifica se o cliente existe
        if not self.cliente_repo.get_by_id(agendamento.cliente_id):
            raise BusinessException(
                error_code="CLIENT_NOT_FOUND",
                message="Cliente não encontrado.",
                details={"requested_cliente_id": agendamento.cliente_id}
            )
            
        # 2. Verifica se o profissional existe
        if not self.profissional_repo.get_by_id(agendamento.profissional_id):
            raise BusinessException(
                error_code="PROFESSIONAL_NOT_FOUND",
                message="Profissional não encontrado.",
                details={"requested_profissional_id": agendamento.profissional_id}
            )
            
        # 3. Verifica se o serviço existe
        if not self.servico_repo.get_by_id(agendamento.servico_id):
            raise BusinessException(
                error_code="SERVICE_NOT_FOUND",
                message="Serviço não encontrado.",
                details={"requested_servico_id": agendamento.servico_id}
            )

        # 4. IMPLEMENTAÇÃO DA RN-001: Valida choque de horários para o mesmo profissional
        if self.agendamento_repo.verificar_conflito(agendamento.profissional_id, agendamento.data_hora):
            raise BusinessException(
                error_code="RESERVATION_CONFLICT",
                message="O profissional escolhido já possui um agendamento ativo neste horário.",
                details={
                    "conflicting_professional_id": agendamento.profissional_id,
                    "period": {
                        "start": agendamento.data_hora.isoformat() if hasattr(agendamento.data_hora, 'isoformat') else str(agendamento.data_hora)
                    }
                }
            )

        return self.agendamento_repo.create(agendamento)

    def alterar_status_agendamento(self, agendamento_id: int, novo_status: str):
        from datetime import datetime # Importação rápida para checar o horário
        
        agendamento = self.agendamento_repo.get_by_id(agendamento_id)
        if not agendamento:
            raise BusinessException(
                error_code="RESERVATION_NOT_FOUND",
                message="Agendamento não encontrado.",
                details={"requested_agendamento_id": agendamento_id}
            )
        
        # IMPLEMENTAÇÃO DA RN-005: Se a data do agendamento for menor que a hora atual, bloqueia
        if agendamento.data_hora.replace(tzinfo=None) < datetime.now():
            raise BusinessException(
                error_code="PAST_RESERVATION_MODIFICATION_DENIED",
                message="Não é permitido alterar o status de um agendamento que já foi realizado no passado.",
                details={
                    "agendamento_id": agendamento_id,
                    "agendamento_data_hora": agendamento.data_hora.isoformat() if hasattr(agendamento.data_hora, 'isoformat') else str(agendamento.data_hora),
                    "current_time": datetime.now().isoformat()
                }
            )
        
        return self.agendamento_repo.atualizar_status(agendamento, novo_status)