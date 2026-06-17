from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.core.config import engine, Base
from app.models.models import Cliente, Profissional, Servico, Agendamento
from app.exceptions import BusinessException, business_exception_handler
# Alterado de .routes para .router para bater com o seu arquivo físico!
# Garante as tabelas no banco de dados
# Base.metadata.create_all(bind=engine)
from app.routers.router import router

app = FastAPI(title="AgendaMax API", description="Sistema de Gestão e Agendamentos para Salões e Barbearias")

app.include_router(router)
app.add_exception_handler(BusinessException, business_exception_handler)



@app.get("/", tags=["Root"])
def read_root():
    return {"status": "AgendaMax API rodando com sucesso e com rotas integradas!"}