"""
Checker principal - orquestra as verificações de URL.
"""

import socket
from typing import Any, Optional
from urllib.parse import urlparse

import requests

try:
    from .rules import ALL_RULES
    from .utils import normalize_url, validate_url, calculate_verdict, structured_log
except ImportError:
    from rules import ALL_RULES
    from utils import normalize_url, validate_url, calculate_verdict, structured_log


# Configurações
MAX_REDIRECTS = 3
REQUEST_TIMEOUT = 5


def check_dns(url: str) -> tuple[bool, int, str]:
    """Verifica se o domínio resolve via DNS."""
    try:
        parsed = urlparse(url)
        host = parsed.netloc.split(":")[0]  # Remove porta
        
        # Remove @ se houver (userinfo)
        if "@" in host:
            host = host.split("@")[-1]
        
        socket.gethostbyname(host)
        return (True, 0, f"DNS OK: {host} resolve")
    except socket.gaierror:
        return (False, 20, f"DNS não resolve: domínio inexistente")
    except Exception as e:
        return (False, 10, f"Erro DNS: {str(e)}")


def follow_redirects(url: str) -> tuple[str, int, list[str]]:
    """
    Segue redirects e retorna URL final, contagem e chain.
    """
    chain = [url]
    current_url = url
    redirect_count = 0
    
    try:
        # Usa HEAD para ser mais rápido
        response = requests.head(
            url,
            allow_redirects=True,
            timeout=REQUEST_TIMEOUT,
            headers={"User-Agent": "LinkChecker/1.0"}
        )
        
        # Conta redirects através do history
        redirect_count = len(response.history)
        
        if redirect_count > 0:
            chain = [r.url for r in response.history] + [response.url]
            current_url = response.url
        
    except requests.exceptions.TooManyRedirects:
        redirect_count = MAX_REDIRECTS + 1
    except requests.exceptions.RequestException:
        # Ignora erros de request, não é crítico
        pass
    
    return current_url, redirect_count, chain


def check_redirects(redirect_count: int) -> tuple[bool, int, str]:
    """Avalia risco baseado na quantidade de redirects."""
    if redirect_count == 0:
        return (True, 0, "Sem redirects")
    elif redirect_count <= 2:
        return (True, 5, f"{redirect_count} redirect(s) - normal")
    elif redirect_count <= MAX_REDIRECTS:
        return (False, 15, f"{redirect_count} redirects - suspeito")
    else:
        return (False, 25, f"Muitos redirects (>{MAX_REDIRECTS}) - perigoso")


def run_all_checks(url: str) -> dict[str, Any]:
    """
    Executa todas as verificações em uma URL.
    Retorna resultado estruturado.
    """
    # Normaliza URL
    normalized_url = normalize_url(url)
    
    # Valida formato
    is_valid, error = validate_url(normalized_url)
    if not is_valid:
        return {
            "input_url": url,
            "final_url": url,
            "risk_score": 100,
            "verdict": "dangerous",
            "checks": [
                {"name": "validation", "ok": False, "risk": 100, "details": error}
            ],
            "error": error
        }
    
    checks = []
    total_risk = 0
    
    # Executa todas as regras estáticas
    for rule_name, rule_func in ALL_RULES:
        try:
            ok, risk, details = rule_func(normalized_url)
            checks.append({
                "name": rule_name,
                "ok": ok,
                "risk": risk,
                "details": details
            })
            total_risk += risk
        except Exception as e:
            structured_log("error", f"Erro na regra {rule_name}", error=str(e))
            checks.append({
                "name": rule_name,
                "ok": False,
                "risk": 5,
                "details": f"Erro ao verificar: {str(e)}"
            })
            total_risk += 5
    
    # Verifica DNS
    dns_ok, dns_risk, dns_details = check_dns(normalized_url)
    checks.append({
        "name": "dns",
        "ok": dns_ok,
        "risk": dns_risk,
        "details": dns_details
    })
    total_risk += dns_risk
    
    # Segue redirects (apenas se DNS OK)
    final_url = normalized_url
    if dns_ok:
        try:
            final_url, redirect_count, chain = follow_redirects(normalized_url)
            redirect_ok, redirect_risk, redirect_details = check_redirects(redirect_count)
            checks.append({
                "name": "redirects",
                "ok": redirect_ok,
                "risk": redirect_risk,
                "details": redirect_details
            })
            total_risk += redirect_risk
            
            # Se URL final é diferente, analisa também
            if final_url != normalized_url:
                checks.append({
                    "name": "final_url",
                    "ok": True,
                    "risk": 0,
                    "details": f"Redireciona para: {final_url[:100]}"
                })
        except Exception:
            checks.append({
                "name": "redirects",
                "ok": True,
                "risk": 0,
                "details": "Não foi possível verificar redirects"
            })
    
    # Limita score a 100
    risk_score = min(total_risk, 100)
    verdict = calculate_verdict(risk_score)
    
    structured_log(
        "info",
        "URL verificada",
        input_url=url,
        risk_score=risk_score,
        verdict=verdict
    )
    
    return {
        "input_url": url,
        "final_url": final_url,
        "risk_score": risk_score,
        "verdict": verdict,
        "checks": checks
    }
