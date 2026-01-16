# API - Link Checker
FROM python:3.11-slim

WORKDIR /app

# Instala dependências
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia código
COPY src/ ./src/

# Expõe porta
EXPOSE 8000

# Comando de execução
CMD ["python", "src/local_server.py"]
