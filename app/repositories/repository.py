from sqlalchemy.orm import Session
from app.models.models import Cliente, Profissional, Servico, Agendamento, StatusAgendamento
# Altere a linha 3 para o singular:
from app.schemas.schema import ClienteCreate, ProfissionalCreate, ServicoCreate, AgendamentoCreate
from datetime import datetime

class BaseRepository:
    def __init__(self, db: Session):
        self.db = db

# --- REPOSITÓRIO DE CLIENTES ---
class ClienteRepository(BaseRepository):
    def create(self, cliente: ClienteCreate) -> Cliente:
        db_cliente = Cliente(nome=cliente.nome, email=cliente.email, telefone=cliente.telefone)
        self.db.add(db_cliente)
        self.db.commit()
        self.db.refresh(db_cliente)
        return db_cliente

    def get_by_id(self, cliente_id: int) -> Cliente:
        return self.db.query(Cliente).filter(Cliente.id == cliente_id).first()

    def get_by_email(self, email: str) -> Cliente:
        return self.db.query(Cliente).filter(Cliente.email == email).first()

# --- REPOSITÓRIO DE PROFISSIONAIS ---
class ProfissionalRepository(BaseRepository):
    def create(self, profissional: ProfissionalCreate) -> Profissional:
        db_prof = Profissional(nome=profissional.nome, especialidade=profissional.especialidade)
        self.db.add(db_prof)
        self.db.commit()
        self.db.refresh(db_prof)
        return db_prof

    def get_by_id(self, profissional_id: int) -> Profissional:
        return self.db.query(Profissional).filter(Profissional.id == profissional_id).first()

# --- REPOSITÓRIO DE SERVIÇOS ---
class ServicoRepository(BaseRepository):
    def create(self, servico: ServicoCreate) -> Servico:
        db_servico = Servico(
            nome=servico.nome, 
            preco=servico.preco, 
            duracao_minutos=servico.duracao_minutos, 
            categoria=servico.categoria
        )
        self.db.add(db_servico)
        self.db.commit()
        self.db.refresh(db_servico)
        return db_servico

    def get_by_id(self, servico_id: int) -> Servico:
        return self.db.query(Servico).filter(Servico.id == servico_id).first()

# --- REPOSITÓRIO DE AGENDAMENTOS ---
class AgendamentoRepository(BaseRepository):
    def create(self, agendamento: AgendamentoCreate) -> Agendamento:
        db_agendamento = Agendamento(
            cliente_id=agendamento.cliente_id,
            profissional_id=agendamento.profissional_id,
            servico_id=agendamento.servico_id,
            data_hora=agendamento.data_hora,
            status=StatusAgendamento.AGENDADO.value
        )
        self.db.add(db_agendamento)
        self.db.commit()
        self.db.refresh(db_agendamento)
        return db_agendamento

    def get_by_id(self, agendamento_id: int) -> Agendamento:
        return self.db.query(Agendamento).filter(Agendamento.id == agendamento_id).first()

    # Método para a RN-001 (Checar choque de horários)
    def verificar_conflito(self, profissional_id: int, data_hora: datetime) -> bool:
        conflito = self.db.query(Agendamento).filter(
            Agendamento.profissional_id == profissional_id,
            Agendamento.data_hora == data_hora,
            Agendamento.status != StatusAgendamento.CANCELADO.value
        ).first()
        return conflito is not None

    def atualizar_status(self, agendamento: Agendamento, novo_status: str) -> Agendamento:
        agendamento.status = novo_status
        self.db.commit()
        self.db.refresh(agendamento)
        return agendamento