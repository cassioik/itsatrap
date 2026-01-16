"""
AWS Lambda handler para o Link Checker API.
Endpoint: POST /check
"""

import json
import logging
from typing import Any

try:
    from .checker import run_all_checks
    from .utils import structured_log
except ImportError:
    from checker import run_all_checks
    from utils import structured_log

# Configura logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# CORS headers
CORS_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type"
}


def build_response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    """Constrói resposta HTTP formatada."""
    return {
        "statusCode": status_code,
        "headers": CORS_HEADERS,
        "body": json.dumps(body, ensure_ascii=False)
    }


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    """
    Handler principal da Lambda.
    
    Espera:
        POST /check
        Body: {"url": "https://..."}
    
    Retorna:
        {
            "input_url": "...",
            "final_url": "...",
            "risk_score": 0-100,
            "verdict": "safe|suspect|dangerous",
            "checks": [...]
        }
    """
    
    # Handle OPTIONS (CORS preflight)
    http_method = event.get("requestContext", {}).get("http", {}).get("method", "")
    if http_method == "OPTIONS":
        return build_response(200, {"message": "OK"})
    
    # Valida método
    if http_method != "POST":
        return build_response(405, {"error": "Method not allowed. Use POST."})
    
    # Parse body
    try:
        body = event.get("body", "")
        if isinstance(body, str):
            body = json.loads(body) if body else {}
    except json.JSONDecodeError:
        return build_response(400, {"error": "Invalid JSON body"})
    
    # Extrai URL
    url = body.get("url", "").strip()
    
    if not url:
        return build_response(400, {"error": "Missing 'url' in request body"})
    
    # Log da requisição
    structured_log(
        "info",
        "Requisição recebida",
        url=url[:200],  # Trunca para log
        source_ip=event.get("requestContext", {}).get("http", {}).get("sourceIp", "unknown")
    )
    
    try:
        # Executa verificações
        result = run_all_checks(url)
        return build_response(200, result)
        
    except Exception as e:
        structured_log("error", "Erro ao processar URL", error=str(e), url=url[:100])
        return build_response(500, {
            "error": "Internal server error",
            "message": "Erro ao verificar URL. Tente novamente."
        })


# Para testes locais
if __name__ == "__main__":
    # Simula uma requisição
    test_event = {
        "requestContext": {"http": {"method": "POST"}},
        "body": json.dumps({"url": "https://bit.ly/teste"})
    }
    result = lambda_handler(test_event, None)
    print(json.dumps(json.loads(result["body"]), indent=2))
