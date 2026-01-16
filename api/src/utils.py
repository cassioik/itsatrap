"""
Utilitários para o Link Checker.
"""

import re
import json
import logging
from datetime import datetime
from typing import Optional
from urllib.parse import urlparse, urlunparse

# Configura logging estruturado
logger = logging.getLogger(__name__)


def normalize_url(url: str) -> str:
    """
    Normaliza uma URL para análise consistente.
    - Adiciona scheme se não existir
    - Converte para minúsculas o domínio
    - Remove trailing slash
    """
    url = url.strip()
    
    # Adiciona https:// se não tiver scheme
    if not re.match(r"^https?://", url, re.IGNORECASE):
        url = "https://" + url
    
    parsed = urlparse(url)
    
    # Normaliza o domínio para minúsculas
    netloc = parsed.netloc.lower()
    
    # Remove trailing slash do path se for só "/"
    path = parsed.path
    if path == "/":
        path = ""
    
    normalized = urlunparse((
        parsed.scheme.lower(),
        netloc,
        path,
        parsed.params,
        parsed.query,
        ""  # Remove fragment
    ))
    
    return normalized


def validate_url(url: str) -> tuple[bool, str]:
    """
    Valida se a URL tem formato válido.
    Retorna: (is_valid, error_message)
    """
    if not url or not url.strip():
        return False, "URL vazia"
    
    try:
        parsed = urlparse(url)
        
        if not parsed.scheme:
            return False, "URL sem protocolo"
        
        if parsed.scheme not in ("http", "https"):
            return False, f"Protocolo não suportado: {parsed.scheme}"
        
        if not parsed.netloc:
            return False, "URL sem domínio"
        
        # Valida caracteres básicos
        if len(url) > 2048:
            return False, "URL muito longa (máx 2048 chars)"
        
        return True, ""
        
    except Exception as e:
        return False, f"URL inválida: {str(e)}"


def calculate_verdict(risk_score: int) -> str:
    """
    Calcula o veredito baseado no score de risco.
    - safe: score < 30
    - suspect: score 30-70
    - dangerous: score > 70
    """
    if risk_score < 30:
        return "safe"
    elif risk_score <= 70:
        return "suspect"
    else:
        return "dangerous"


def get_verdict_emoji(verdict: str) -> str:
    """Retorna emoji para o veredito."""
    emojis = {
        "safe": "✅",
        "suspect": "⚠️",
        "dangerous": "❌"
    }
    return emojis.get(verdict, "❓")


def structured_log(
    level: str,
    message: str,
    **extra
) -> None:
    """
    Gera log estruturado em JSON para CloudWatch.
    """
    log_entry = {
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "level": level.upper(),
        "message": message,
        **extra
    }
    
    log_func = getattr(logger, level.lower(), logger.info)
    log_func(json.dumps(log_entry))


def safe_get_domain(url: str) -> Optional[str]:
    """Extrai domínio de forma segura."""
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except Exception:
        return None
