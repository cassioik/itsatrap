"""
Testes para utilitários.
"""

import pytest
from src.utils import normalize_url, validate_url, calculate_verdict


class TestNormalizeUrl:
    """Testes para normalização de URL."""
    
    def test_adds_https_if_missing(self):
        result = normalize_url("google.com")
        assert result.startswith("https://")
    
    def test_keeps_existing_https(self):
        result = normalize_url("https://google.com")
        assert result == "https://google.com"
    
    def test_keeps_http(self):
        result = normalize_url("http://example.com")
        assert result.startswith("http://")
    
    def test_lowercases_domain(self):
        result = normalize_url("https://GOOGLE.COM")
        assert "google.com" in result
    
    def test_removes_trailing_slash(self):
        result = normalize_url("https://google.com/")
        assert not result.endswith("/")
    
    def test_strips_whitespace(self):
        result = normalize_url("  https://google.com  ")
        assert result == "https://google.com"


class TestValidateUrl:
    """Testes para validação de URL."""
    
    def test_valid_https_url(self):
        is_valid, error = validate_url("https://google.com")
        assert is_valid is True
        assert error == ""
    
    def test_valid_http_url(self):
        is_valid, error = validate_url("http://example.com")
        assert is_valid is True
    
    def test_empty_url(self):
        is_valid, error = validate_url("")
        assert is_valid is False
        assert "vazia" in error.lower()
    
    def test_no_scheme(self):
        is_valid, error = validate_url("google.com")
        assert is_valid is False
    
    def test_unsupported_scheme(self):
        is_valid, error = validate_url("ftp://files.com")
        assert is_valid is False
        assert "não suportado" in error.lower()
    
    def test_very_long_url(self):
        long_url = "https://example.com/" + "a" * 3000
        is_valid, error = validate_url(long_url)
        assert is_valid is False
        assert "longa" in error.lower()


class TestCalculateVerdict:
    """Testes para cálculo de veredito."""
    
    def test_low_score_is_safe(self):
        assert calculate_verdict(0) == "safe"
        assert calculate_verdict(15) == "safe"
        assert calculate_verdict(29) == "safe"
    
    def test_medium_score_is_suspect(self):
        assert calculate_verdict(30) == "suspect"
        assert calculate_verdict(50) == "suspect"
        assert calculate_verdict(70) == "suspect"
    
    def test_high_score_is_dangerous(self):
        assert calculate_verdict(71) == "dangerous"
        assert calculate_verdict(85) == "dangerous"
        assert calculate_verdict(100) == "dangerous"
