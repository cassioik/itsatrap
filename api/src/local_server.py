"""
Servidor local para testar o Link Checker sem AWS.
Usa http.server nativo do Python.
"""

import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse
import sys
import os

# Adiciona src ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from checker import run_all_checks

PORT = 8000


class LinkCheckerHandler(BaseHTTPRequestHandler):
    """Handler HTTP para o servidor local."""
    
    def _send_cors_headers(self):
        """Envia headers CORS."""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS, GET")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Content-Type", "application/json")
    
    def _send_json(self, status: int, data: dict):
        """Envia resposta JSON."""
        self.send_response(status)
        self._send_cors_headers()
        self.end_headers()
        response = json.dumps(data, ensure_ascii=False, indent=2)
        self.wfile.write(response.encode("utf-8"))
    
    def do_OPTIONS(self):
        """Handle CORS preflight."""
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()
    
    def do_GET(self):
        """Handle GET - página de status."""
        if self.path == "/" or self.path == "/health":
            self._send_json(200, {
                "status": "ok",
                "service": "Link Checker API",
                "version": "0.1.0",
                "endpoints": {
                    "POST /check": "Verifica uma URL"
                }
            })
        else:
            self._send_json(404, {"error": "Not found"})
    
    def do_POST(self):
        """Handle POST /check."""
        if self.path != "/check":
            self._send_json(404, {"error": "Not found. Use POST /check"})
            return
        
        # Lê body
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            self._send_json(400, {"error": "Empty body"})
            return
        
        try:
            body = self.rfile.read(content_length).decode("utf-8")
            data = json.loads(body)
        except json.JSONDecodeError:
            self._send_json(400, {"error": "Invalid JSON"})
            return
        
        # Extrai URL
        url = data.get("url", "").strip()
        if not url:
            self._send_json(400, {"error": "Missing 'url' in body"})
            return
        
        print(f"\n🔍 Verificando: {url}")
        
        try:
            result = run_all_checks(url)
            
            # Log colorido
            verdict = result["verdict"]
            score = result["risk_score"]
            emoji = "✅" if verdict == "safe" else "⚠️" if verdict == "suspect" else "❌"
            print(f"{emoji} Score: {score} | Verdict: {verdict}")
            
            self._send_json(200, result)
            
        except Exception as e:
            print(f"❌ Erro: {e}")
            self._send_json(500, {"error": str(e)})
    
    def log_message(self, format, *args):
        """Customiza log."""
        print(f"[{self.log_date_time_string()}] {args[0]}")


def main():
    """Inicia o servidor."""
    print(f"""
╔═══════════════════════════════════════════════╗
║  🪤 Link Checker - Servidor Local             ║
╠═══════════════════════════════════════════════╣
║  URL: http://localhost:{PORT}                   ║
║                                               ║
║  Endpoints:                                   ║
║    GET  /        → Status                     ║
║    POST /check   → Verifica URL               ║
║                                               ║
║  Exemplo:                                     ║
║    curl -X POST http://localhost:{PORT}/check  ║
║         -H "Content-Type: application/json"   ║
║         -d '{{"url": "https://bit.ly/test"}}'  ║
╚═══════════════════════════════════════════════╝
    """)
    
    server = HTTPServer(("", PORT), LinkCheckerHandler)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Servidor encerrado.")
        server.shutdown()


if __name__ == "__main__":
    main()
