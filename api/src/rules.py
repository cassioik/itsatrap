"""
Regras de verificação de URLs suspeitas.
Cada função retorna: (ok: bool, risk: int, details: str)
"""

import re
from urllib.parse import urlparse
from typing import Tuple

# Tipo de retorno padrão das regras
RuleResult = Tuple[bool, int, str]

# Listas de detecção
SHORTENERS = frozenset([
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly", "is.gd",
    "buff.ly", "adf.ly", "bit.do", "mcaf.ee", "su.pr", "j.mp",
    "tiny.cc", "cutt.ly", "rb.gy", "shorturl.at", "t.ly", "v.gd"
])

SUSPICIOUS_TLDS = frozenset([
    ".xyz", ".top", ".click", ".work", ".link", ".gq", ".ml",
    ".cf", ".tk", ".ga", ".buzz", ".rest", ".monster", ".icu",
    ".cam", ".space", ".site", ".online", ".live", ".fun"
])

SUSPICIOUS_KEYWORDS = frozenset([
    "login", "signin", "verify", "account", "secure", "update",
    "confirm", "banking", "wallet", "password", "credential",
    "pix", "banco", "bradesco", "itau", "santander", "nubank",
    "caixa", "bb", "boleto", "fatura", "nfe", "danfe", "cpf",
    "promo", "premio", "gift", "winner", "free", "gratis"
])


def is_https(url: str) -> RuleResult:
    """Verifica se a URL usa HTTPS."""
    parsed = urlparse(url)
    if parsed.scheme == "https":
        return (True, 0, "HTTPS OK")
    elif parsed.scheme == "http":
        return (False, 20, "HTTP sem criptografia - risco elevado")
    else:
        return (False, 10, f"Protocolo desconhecido: {parsed.scheme}")


def is_shortener(url: str) -> RuleResult:
    """Detecta se é um serviço de encurtamento de URL."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower().removeprefix("www.")
    
    if domain in SHORTENERS:
        return (False, 25, f"Encurtador detectado: {domain}")
    return (True, 0, "Não é encurtador")


def has_suspicious_tld(url: str) -> RuleResult:
    """Verifica se o TLD é suspeito."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    for tld in SUSPICIOUS_TLDS:
        if domain.endswith(tld):
            return (False, 15, f"TLD suspeito: {tld}")
    return (True, 0, "TLD OK")


def has_suspicious_keywords(url: str) -> RuleResult:
    """Detecta palavras-chave suspeitas no path e query."""
    parsed = urlparse(url)
    full_path = f"{parsed.path} {parsed.query}".lower()
    
    found = []
    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword in full_path:
            found.append(keyword)
    
    if found:
        risk = min(len(found) * 10, 30)  # max 30
        return (False, risk, f"Palavras suspeitas: {', '.join(found[:5])}")
    return (True, 0, "Sem palavras suspeitas")


def check_domain_length(url: str) -> RuleResult:
    """Domínios muito longos são suspeitos."""
    parsed = urlparse(url)
    domain = parsed.netloc
    
    if len(domain) > 50:
        return (False, 20, f"Domínio muito longo: {len(domain)} caracteres")
    elif len(domain) > 35:
        return (False, 10, f"Domínio longo: {len(domain)} caracteres")
    return (True, 0, f"Tamanho do domínio OK: {len(domain)} chars")


def has_punycode_or_unicode(url: str) -> RuleResult:
    """Detecta caracteres unicode/punycode (homograph attack)."""
    parsed = urlparse(url)
    domain = parsed.netloc
    
    # Detecta punycode (xn--)
    if "xn--" in domain.lower():
        return (False, 30, "Punycode detectado - possível homograph attack")
    
    # Detecta caracteres não-ASCII
    try:
        domain.encode("ascii")
    except UnicodeEncodeError:
        return (False, 25, "Caracteres unicode no domínio - possível spoofing")
    
    return (True, 0, "Domínio sem caracteres suspeitos")


def has_ip_address(url: str) -> RuleResult:
    """Detecta se a URL usa IP ao invés de domínio."""
    parsed = urlparse(url)
    host = parsed.netloc.split(":")[0]  # Remove porta se houver
    
    # IPv4 pattern
    ipv4_pattern = r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$"
    if re.match(ipv4_pattern, host):
        return (False, 25, f"URL usando IP direto: {host}")
    
    # IPv6 pattern básico
    if host.startswith("[") and host.endswith("]"):
        return (False, 25, "URL usando IPv6 direto")
    
    return (True, 0, "Usando domínio, não IP")


def has_suspicious_port(url: str) -> RuleResult:
    """Detecta portas não-padrão."""
    parsed = urlparse(url)
    
    # Extrai porta se existir
    if ":" in parsed.netloc:
        parts = parsed.netloc.rsplit(":", 1)
        if len(parts) == 2 and parts[1].isdigit():
            port = int(parts[1])
            standard_ports = {80, 443, 8080, 8443}
            if port not in standard_ports:
                return (False, 15, f"Porta não-padrão: {port}")
    
    return (True, 0, "Porta padrão ou não especificada")


def has_at_symbol(url: str) -> RuleResult:
    """Detecta @ no URL (técnica de phishing)."""
    parsed = urlparse(url)
    
    if "@" in parsed.netloc:
        return (False, 30, "Símbolo @ detectado - possível phishing")
    return (True, 0, "Sem @ no domínio")


def has_multiple_subdomains(url: str) -> RuleResult:
    """Detecta excesso de subdomínios."""
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    # Remove porta e @ se houver
    if "@" in domain:
        domain = domain.split("@")[-1]
    if ":" in domain:
        domain = domain.split(":")[0]
    
    parts = domain.split(".")
    if len(parts) > 4:
        return (False, 15, f"Muitos subdomínios: {len(parts) - 2} níveis")
    return (True, 0, f"Subdomínios OK: {len(parts) - 2} níveis")


# Lista de todas as regras para execução
ALL_RULES = [
    ("https", is_https),
    ("shortener", is_shortener),
    ("suspicious_tld", has_suspicious_tld),
    ("suspicious_keywords", has_suspicious_keywords),
    ("domain_length", check_domain_length),
    ("punycode", has_punycode_or_unicode),
    ("ip_address", has_ip_address),
    ("suspicious_port", has_suspicious_port),
    ("at_symbol", has_at_symbol),
    ("subdomains", has_multiple_subdomains),
]
