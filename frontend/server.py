#!/usr/bin/env python3
"""
Local Development Server for Frontend
Serves the frontend application on http://localhost:8080
"""

import os
import sys
import http.server
import socketserver
from pathlib import Path

# Get the frontend directory - ensure we're in the right place
FRONTEND_DIR = Path(__file__).parent.absolute()
print(f"DEBUG: Script location: {__file__}")
print(f"DEBUG: Frontend directory: {FRONTEND_DIR}")
print(f"DEBUG: Index.html exists: {(FRONTEND_DIR / 'index.html').exists()}")

# Change to frontend directory
os.chdir(FRONTEND_DIR)
print(f"DEBUG: Changed working directory to: {os.getcwd()}")

PORT = 8080

class CustomHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        """Add CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()
    
    def log_message(self, format, *args):
        """Custom logging"""
        print(f"[{self.client_address[0]}] {format % args}")

def start_server():
    """Start local development server"""
    print("\n" + "=" * 60)
    print("Abhyas Academy - Frontend Development Server")
    print("=" * 60)
    print(f"📁 Serving from: {FRONTEND_DIR}")
    print(f"🌐 URL: http://localhost:{PORT}")
    print(f"📄 File to open: http://localhost:{PORT}/index.html")
    print("\n⌨️  Press Ctrl+C to stop the server")
    print("-" * 60 + "\n")

    try:
        with socketserver.TCPServer(("", PORT), CustomHTTPRequestHandler) as httpd:
            print(f"✓ Server running...")
            print(f"✓ Open http://localhost:{PORT} in your browser\n")
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped.")
        sys.exit(0)
    except OSError as e:
        if e.errno == 48 or e.errno == 98:  # Address already in use
            print(f"\n✗ Port {PORT} is already in use.")
            print(f"   Solutions:")
            print(f"   1. Try a different port: python server.py --port 8081")
            print(f"   2. Or use built-in server: python -m http.server 8080")
        else:
            print(f"\n✗ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    start_server()
