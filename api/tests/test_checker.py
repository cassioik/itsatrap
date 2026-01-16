"""
Testes de integração para o checker.
"""

import pytest
from src.checker import run_all_checks


class TestCheckerIntegration:
    """Testes de integração do checker."""
    
    def test_safe_url(self):
        """URL segura deve ter score baixo."""
        result = run_all_checks("https://google.com")
        assert result["verdict"] in ("safe", "suspect")
        assert result["risk_score"] < 50
        assert "input_url" in result
        assert "checks" in result
    
    def test_http_url_adds_risk(self):
        """HTTP deve adicionar risco."""
        result = run_all_checks("http://example.com")
        https_check = next(c for c in result["checks"] if c["name"] == "https")
        assert https_check["ok"] is False
        assert https_check["risk"] > 0
    
    def test_shortener_detected(self):
        """Encurtador deve ser detectado."""
        result = run_all_checks("https://bit.ly/abc123")
        shortener_check = next(c for c in result["checks"] if c["name"] == "shortener")
        assert shortener_check["ok"] is False
        assert "bit.ly" in shortener_check["details"]
    
    def test_suspicious_tld(self):
        """TLD suspeito deve ser detectado."""
        result = run_all_checks("https://malware.xyz")
        tld_check = next(c for c in result["checks"] if c["name"] == "suspicious_tld")
        assert tld_check["ok"] is False
    
    def test_phishing_url_high_score(self):
        """URL com múltiplos sinais deve ter score alto."""
        result = run_all_checks("http://xn--80ak6aa92e.xyz/login/pix?banco=verify")
        assert result["risk_score"] > 50
        assert result["verdict"] in ("suspect", "dangerous")
    
    def test_invalid_url_returns_error(self):
        """URL inválida deve retornar erro."""
        result = run_all_checks("")
        assert result["verdict"] == "dangerous"
        assert "error" in result
    
    def test_ip_address_url(self):
        """URL com IP deve ser detectada."""
        result = run_all_checks("https://192.168.1.1/admin")
        ip_check = next(c for c in result["checks"] if c["name"] == "ip_address")
        assert ip_check["ok"] is False
    
    def test_at_symbol_phishing(self):
        """URL com @ deve ser detectada."""
        result = run_all_checks("https://google.com@evil.com")
        at_check = next(c for c in result["checks"] if c["name"] == "at_symbol")
        assert at_check["ok"] is False
    
    def test_result_structure(self):
        """Resultado deve ter estrutura correta."""
        result = run_all_checks("https://example.com")
        
        assert "input_url" in result
        assert "final_url" in result
        assert "risk_score" in result
        assert "verdict" in result
        assert "checks" in result
        
        assert isinstance(result["risk_score"], int)
        assert 0 <= result["risk_score"] <= 100
        assert result["verdict"] in ("safe", "suspect", "dangerous")
        
        for check in result["checks"]:
            assert "name" in check
            assert "ok" in check
            assert "risk" in check
            assert "details" in check
