import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.main import app, Base
from app.exceptions import BusinessException, business_exception_handler

# Garante que o handler de erro está registrado também para o ambiente de testes
app.add_exception_handler(BusinessException, business_exception_handler)

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_db.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

@pytest.fixture
def client(session):
    def override_dependency():
        try:
            yield session
        finally:
            session.close()
    
    for dependency in app.dependency_overrides:
        app.dependency_overrides[dependency] = override_dependency
        
    try:
        from app.main import get_db
        app.dependency_overrides[get_db] = override_dependency
    except ImportError:
        pass

    # raise_server_exceptions=False impede que o cliente de teste "morra" quando um raise acontece
    yield TestClient(app, raise_server_exceptions=False)
    app.dependency_overrides.clear()