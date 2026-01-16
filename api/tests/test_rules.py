"""
Testes para o módulo de regras.
"""

import pytest
from src.rules import (
    is_https,
    is_shortener,
    has_suspicious_tld,
    has_suspicious_keywords,
    check_domain_length,
    has_punycode_or_unicode,
    has_ip_address,
    has_suspicious_port,
    has_at_symbol,
    has_multiple_subdomains,
)


class TestIsHttps:
    """Testes para verificação de HTTPS."""
    
    def test_https_url_is_safe(self):
        ok, risk, _ = is_https("https://google.com")
        assert ok is True
        assert risk == 0
    
    def test_http_url_is_risky(self):
        ok, risk, _ = is_https("http://example.com")
        assert ok is False
        assert risk == 20
    
    def test_unknown_scheme(self):
        ok, risk, _ = is_https("ftp://files.com")
        assert ok is False
        assert risk == 10


class TestIsShortener:
    """Testes para detecção de encurtadores."""
    
    def test_bit_ly_detected(self):
        ok, risk, details = is_shortener("https://bit.ly/abc123")
        assert ok is False
        assert risk == 25
        assert "bit.ly" in details
    
    def test_tinyurl_detected(self):
        ok, risk, _ = is_shortener("https://tinyurl.com/xyz")
        assert ok is False
        assert risk == 25
    
    def test_normal_url_ok(self):
        ok, risk, _ = is_shortener("https://google.com/search")
        assert ok is True
        assert risk == 0
    
    def test_www_prefix_removed(self):
        ok, risk, _ = is_shortener("https://www.bit.ly/test")
        assert ok is False


class TestSuspiciousTld:
    """Testes para TLDs suspeitos."""
    
    def test_xyz_is_suspicious(self):
        ok, risk, _ = has_suspicious_tld("https://malware.xyz")
        assert ok is False
        assert risk == 15
    
    def test_click_is_suspicious(self):
        ok, risk, _ = has_suspicious_tld("https://phishing.click")
        assert ok is False
    
    def test_com_is_ok(self):
        ok, risk, _ = has_suspicious_tld("https://google.com")
        assert ok is True
        assert risk == 0
    
    def test_org_is_ok(self):
        ok, risk, _ = has_suspicious_tld("https://wikipedia.org")
        assert ok is True


class TestSuspiciousKeywords:
    """Testes para palavras suspeitas."""
    
    def test_login_in_path(self):
        ok, risk, details = has_suspicious_keywords("https://site.com/login/verify")
        assert ok is False
        assert "login" in details
    
    def test_pix_in_query(self):
        ok, risk, details = has_suspicious_keywords("https://site.com?pix=123")
        assert ok is False
        assert "pix" in details
    
    def test_banco_keyword(self):
        ok, risk, _ = has_suspicious_keywords("https://fake-banco-bradesco.com/login")
        assert ok is False
    
    def test_normal_path_ok(self):
        ok, risk, _ = has_suspicious_keywords("https://blog.com/posts/hello-world")
        assert ok is True
    
    def test_multiple_keywords_higher_risk(self):
        _, risk1, _ = has_suspicious_keywords("https://x.com/login")
        _, risk2, _ = has_suspicious_keywords("https://x.com/login/verify/password")
        assert risk2 > risk1


class TestDomainLength:
    """Testes para tamanho do domínio."""
    
    def test_short_domain_ok(self):
        ok, risk, _ = check_domain_length("https://g.co")
        assert ok is True
        assert risk == 0
    
    def test_normal_domain_ok(self):
        ok, risk, _ = check_domain_length("https://www.google.com")
        assert ok is True
    
    def test_long_domain_medium_risk(self):
        long_domain = "a" * 40 + ".com"
        ok, risk, _ = check_domain_length(f"https://{long_domain}")
        assert ok is False
        assert risk == 10
    
    def test_very_long_domain_high_risk(self):
        very_long = "a" * 55 + ".com"
        ok, risk, _ = check_domain_length(f"https://{very_long}")
        assert ok is False
        assert risk == 20


class TestPunycode:
    """Testes para punycode/unicode."""
    
    def test_punycode_detected(self):
        ok, risk, details = has_punycode_or_unicode("https://xn--80ak6aa92e.com")
        assert ok is False
        assert risk == 30
        assert "Punycode" in details
    
    def test_normal_domain_ok(self):
        ok, risk, _ = has_punycode_or_unicode("https://google.com")
        assert ok is True
        assert risk == 0


class TestIpAddress:
    """Testes para IP no lugar de domínio."""
    
    def test_ipv4_detected(self):
        ok, risk, _ = has_ip_address("https://192.168.1.1/admin")
        assert ok is False
        assert risk == 25
    
    def test_domain_ok(self):
        ok, risk, _ = has_ip_address("https://example.com")
        assert ok is True


class TestSuspiciousPort:
    """Testes para portas suspeitas."""
    
    def test_port_8080_ok(self):
        ok, risk, _ = has_suspicious_port("https://localhost:8080")
        assert ok is True
    
    def test_random_port_suspicious(self):
        ok, risk, _ = has_suspicious_port("https://site.com:31337")
        assert ok is False
        assert risk == 15
    
    def test_no_port_ok(self):
        ok, risk, _ = has_suspicious_port("https://google.com")
        assert ok is True


class TestAtSymbol:
    """Testes para @ no URL (phishing)."""
    
    def test_at_symbol_detected(self):
        ok, risk, _ = has_at_symbol("https://google.com@evil.com")
        assert ok is False
        assert risk == 30
    
    def test_normal_url_ok(self):
        ok, risk, _ = has_at_symbol("https://google.com")
        assert ok is True


class TestMultipleSubdomains:
    """Testes para excesso de subdomínios."""
    
    def test_normal_subdomain_ok(self):
        ok, risk, _ = has_multiple_subdomains("https://www.google.com")
        assert ok is True
    
    def test_two_subdomains_ok(self):
        ok, risk, _ = has_multiple_subdomains("https://mail.app.google.com")
        assert ok is True
    
    def test_many_subdomains_suspicious(self):
        ok, risk, _ = has_multiple_subdomains("https://a.b.c.d.e.evil.com")
        assert ok is False
        assert risk == 15
