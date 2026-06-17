#!/bin/bash

# Aguarda o banco de dados estar completamente pronto
echo "Aguardando o banco de dados iniciar..."
sleep 3

# Executa as migrações do Alembic de dentro do container
echo "Executando migrações do Alembic..."
alembic upgrade head

# Inicia o servidor Uvicorn da API
echo "Iniciando a API com Uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload