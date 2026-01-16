# Makefile - Link Checker (itsatrap.click)

.PHONY: help install test run-api run-web run docker-up docker-down docker-logs clean

help: ## Mostra ajuda
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

# ===== Desenvolvimento Local =====

install: ## Instala dependências Python
	cd api && pip install -r requirements.txt

test: ## Roda testes pytest
	cd api && python -m pytest tests/ -v --cov=src

run-api: ## Inicia API local (porta 8000)
	cd api && python src/local_server.py

run-web: ## Inicia frontend local (porta 8080)
	cd web && python -m http.server 8080

run: ## Inicia API e frontend em paralelo
	@echo "Iniciando API na porta 8000..."
	@cd api && python src/local_server.py &
	@echo "Iniciando frontend na porta 8080..."
	@cd web && python -m http.server 8080

# ===== Docker =====

docker-up: ## Sobe containers com docker-compose
	docker-compose up -d --build

docker-down: ## Para containers
	docker-compose down

docker-logs: ## Mostra logs dos containers
	docker-compose logs -f

docker-rebuild: ## Rebuild e reinicia containers
	docker-compose down
	docker-compose up -d --build

# ===== Limpeza =====

clean: ## Limpa arquivos temporários
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf api/.coverage api/htmlcov 2>/dev/null || true
