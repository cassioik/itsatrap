# 🪤 itsatrap.click - Link Checker

Aplicação web para verificação de URLs suspeitas/maliciosas.

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## 🎯 Objetivo

Detectar links potencialmente perigosos através de análise heurística:
- Phishing
- Encurtadores suspeitos
- Domínios estranhos
- Caracteres unicode/punycode
- Palavras-chave suspeitas

## 📁 Estrutura do Projeto

```
itsatrap/
├── api/                    # Backend (Python Lambda)
│   ├── src/
│   │   ├── handler.py      # Lambda handler
│   │   ├── checker.py      # Orquestrador de checks
│   │   ├── rules.py        # Regras de verificação
│   │   ├── utils.py        # Utilitários
│   │   └── local_server.py # Servidor local
│   ├── tests/              # Testes pytest
│   ├── Dockerfile
│   └── requirements.txt
├── web/                    # Frontend (HTML/CSS/JS)
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── nginx.conf
│   └── Dockerfile
├── infra/                  # Terraform
│   ├── main.tf
│   ├── variables.tf
│   └── outputs.tf
├── docker-compose.yml
├── Makefile
└── README.md
```

---

## 🚀 Quick Start

### Opção 1: Docker (Recomendado)

```bash
# Clone o repositório
git clone https://github.com/cassioik/itsatrap.git
cd itsatrap

# Suba os containers
docker-compose up -d --build

# Acesse
# Frontend: http://localhost:8080
# API:      http://localhost:8000
```

### Opção 2: Local (Python)

```bash
# Clone o repositório
git clone https://github.com/cassioik/itsatrap.git
cd itsatrap

# Instale dependências
cd api
python -m venv venv
 # Linux / Mac
 source venv/bin/activate

 # Windows (PowerShell)
 # venv\Scripts\Activate.ps1

 pip install -r requirements.txt

# Inicie a API (terminal 1)
python src/local_server.py

# Inicie o frontend (terminal 2)
cd ../web
python -m http.server 8080

# Acesse http://localhost:8080
```

### Opção 3: Makefile (Linux/Mac)

```bash
make install    # Instala dependências
make test       # Roda testes
make run-api    # Inicia API
make run-web    # Inicia frontend
make docker-up  # Sobe via Docker
```

---

## 🧪 Testes

```
# Usando Makefile (recomendado)
make test

# Ou diretamente (dentro da pasta api)
cd api
python -m pytest tests/ -v

# Com cobertura
python -m pytest tests/ -v --cov=src --cov-report=html

# Apenas um arquivo
python -m pytest tests/test_rules.py -v
```

---

## 📊 API

### POST /check

Verifica uma URL e retorna análise de risco.

**Request:**
```bash
curl -X POST http://localhost:8000/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://bit.ly/exemplo"}'
```

**Response:**
```json
{
  "input_url": "https://bit.ly/exemplo",
  "final_url": "https://destino-real.com",
  "risk_score": 45,
  "verdict": "suspect",
  "checks": [
    {"name": "https", "ok": true, "risk": 0, "details": "HTTPS OK"},
    {"name": "shortener", "ok": false, "risk": 25, "details": "bit.ly detectado"}
  ]
}
```

### Veredictos

| Score | Verdict | Significado |
|-------|---------|-------------|
| 0-29 | `safe` | ✅ Seguro |
| 30-70 | `suspect` | ⚠️ Suspeito |
| 71-100 | `dangerous` | ❌ Perigoso |

---

## 🔍 Regras de Verificação

| Regra | Risco Max | Descrição |
|-------|-----------|-----------|
| `https` | 20 | HTTP sem criptografia |
| `shortener` | 25 | bit.ly, tinyurl, etc |
| `suspicious_tld` | 15 | .xyz, .top, .click |
| `suspicious_keywords` | 30 | login, pix, banco |
| `domain_length` | 20 | Domínios > 50 chars |
| `punycode` | 30 | Homograph attacks |
| `ip_address` | 25 | URL com IP direto |
| `suspicious_port` | 15 | Portas não-padrão |
| `at_symbol` | 30 | @ no URL (phishing) |
| `subdomains` | 15 | Muitos subdomínios |
| `dns` | 20 | Domínio não resolve |
| `redirects` | 25 | > 3 redirects |

---

## 🐳 Docker

### Comandos úteis

```bash
# Subir containers
docker-compose up -d --build

# Ver logs
docker-compose logs -f

# Parar containers
docker-compose down

# Rebuild completo
docker-compose down && docker-compose up -d --build
```

### Containers

| Container | Porta | Descrição |
|-----------|-------|-----------|
| `itsatrap-api` | 8000 | Backend Python |
| `itsatrap-web` | 8080 | Frontend Nginx |

---

## 🏗️ Infraestrutura AWS

### Pré-requisitos

1. **AWS CLI** configurado com credenciais:
   ```bash
   aws configure
   # AWS Access Key ID: <sua-key>
   # AWS Secret Access Key: <seu-secret>
   # Default region: us-east-1
   ```

2. **Terraform** instalado (v1.5+)

### Deploy (Criar infraestrutura)

```bash
cd infra

# Inicializar (baixa providers e conecta ao state remoto)
terraform init

# Ver o que será criado
terraform plan

# Aplicar (criar recursos)
terraform apply

# Fazer upload do frontend
aws s3 sync ../web/ s3://itsatrap.click-website

# Invalidar cache do CloudFront
aws cloudfront create-invalidation --distribution-id E3TBLSMU5F0M5O --paths "/*"
```

### Destroy (Remover infraestrutura)

```bash
cd infra

# Esvaziar o bucket S3 primeiro (obrigatório)
aws s3 rm s3://itsatrap.click-website --recursive

# Destruir todos os recursos
terraform destroy
```

> ⚠️ **Nota**: A hosted zone do Route53 foi importada, então o domínio NÃO será deletado.

### State Remoto

O Terraform state fica armazenado em S3:
- **Bucket**: `s3://itsatrap-terraform-state/prod/terraform.tfstate`

Isso permite gerenciar a infra de qualquer máquina com credenciais AWS.

### Recursos criados

| Recurso | Descrição |
|---------|-----------|
| **S3** | Bucket para arquivos estáticos |
| **CloudFront** | CDN com HTTPS |
| **Lambda** | Função Python 3.11 |
| **API Gateway** | HTTP API |
| **Route 53** | DNS para itsatrap.click |
| **ACM** | Certificado SSL wildcard |

### Custos estimados

| Recurso | Custo/mês |
|---------|-----------|
| Lambda | ~$0 (free tier: 1M req) |
| API Gateway | ~$0 (free tier: 1M req) |
| S3 + CloudFront | < $0.50 |
| Route53 Zone | $0.50 |
| **Total** | **~$1/mês** |

---

## 📅 Roadmap

### MVP ✅
- [x] Estrutura do projeto
- [x] Backend Python com 12 regras de verificação
- [x] Frontend responsivo (dark theme)
- [x] Docker Compose para dev local
- [x] Testes automatizados (56 testes pytest)
- [x] Deploy AWS (Lambda + API Gateway + S3 + CloudFront)
- [x] Terraform state remoto (S3)
- [x] Domínio + HTTPS (itsatrap.click)

### Próximas melhorias
- [ ] Cache de resultados (DynamoDB)
- [ ] Rate limiting por IP
- [ ] Histórico de verificações
- [ ] API de status/health check
- [ ] CI/CD com GitHub Actions
- [ ] Logs estruturados (CloudWatch Insights)

### Ideias futuras
- [ ] Extensão de navegador
- [ ] Bot Telegram/Discord
- [ ] Verificação em lote (múltiplas URLs)
- [ ] Integração com VirusTotal API
- [ ] Análise de screenshot da página

---

## 🤝 Contribuindo

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-regra`)
3. Commit suas mudanças (`git commit -m 'Adiciona nova regra'`)
4. Push para a branch (`git push origin feature/nova-regra`)
5. Abra um Pull Request

---

## 📄 Licença

MIT © [cassioik](https://github.com/cassioik)
