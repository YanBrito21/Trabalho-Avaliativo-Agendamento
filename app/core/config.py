import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# Busca a URL do banco das variáveis de ambiente do contêiner
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@db:5432/agendamax")

SECRET_KEY = os.getenv("SECRET_KEY", "9b1d56213891a27e3612d480e6c52a38b191c953a81289de67b4010a")
# Cria o motor de conexão do SQLAlchemy
engine = create_engine(DATABASE_URL)

# Cria uma fábrica de sessões para as requisições
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Classe base que todos os nossos modelos de tabela vão herdar
Base = declarative_base()

# Dependência que os endpoints do FastAPI vão usar para abrir/fechar conexão
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()