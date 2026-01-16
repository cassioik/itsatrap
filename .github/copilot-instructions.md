# Copilot Instructions - Link Checker (itsatrap.click)

## Contexto do Projeto
Aplicação web para verificação de URLs suspeitas/maliciosas.
Objetivo: detectar links de phishing, encurtadores suspeitos, domínios estranhos.

## Stack Técnica

### Backend (API)
- **Runtime**: Python 3.11
- **Deploy**: AWS Lambda + API Gateway HTTP API
- **Libs permitidas**: apenas stdlib + requests (ou urllib3)
- **NÃO usar**: frameworks pesados (Django, Flask em prod)

### Frontend
- **Stack**: HTML5 + CSS3 + Vanilla JS
- **Sem frameworks**: projeto simples, sem React/Vue
- **Design**: minimalista, mobile-first

### Infra
- **IaC**: Terraform
- **Cloud**: AWS (Lambda, API Gateway, S3, CloudFront, Route53, ACM)

## Padrões de Código

### Python
- Type hints obrigatórios
- Docstrings em funções públicas
- Funções puras e testáveis
- Logs estruturados (JSON)
- Testes com pytest

### Resposta da API
Sempre retornar JSON com schema:
```json
{
  "input_url": "string",
  "final_url": "string", 
  "risk_score": 0-100,
  "verdict": "safe|suspect|dangerous",
  "checks": [
    {"name": "string", "ok": bool, "risk": 0-100, "details": "string"}
  ]
}
```

### Regras de Verificação
1. `is_https` - Verifica se usa HTTPS
2. `is_shortener` - Detecta encurtadores (bit.ly, tinyurl, etc)
3. `has_suspicious_tld` - TLDs suspeitos (.xyz, .top, .click, etc)
4. `has_suspicious_keywords` - Palavras no path (pix, login, bank, etc)
5. `redirect_count` - Conta redirects (máx 3)
6. `domain_length` - Domínios muito longos
7. `punycode_detection` - Caracteres unicode/punycode

## Limites e Constraints
- Risk score: 0 (seguro) a 100 (perigoso)
- Verdict thresholds: safe < 30, suspect 30-70, dangerous > 70
- Timeout de requests: 5 segundos
- Max redirects: 3
