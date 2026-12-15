#!/usr/bin/env python3
"""
Music AI Studio v74.0 - Lightweight Local CORS Proxy for Alibaba Cloud Qwen API (DashScope)
Run: python qwen_cors_proxy.py
Then select "Proxy Noi Bo Chong CORS (127.0.0.1:8787)" in Step 3.5 of Music AI Studio.
"""
import http.server
import urllib.request
import urllib.error
import os

TARGET_URL = os.environ.get(
    "QWEN_TARGET_URL",
    "https://dashscope-intl.aliyuncs.com/compatible-mode/v1/chat/completions"
)
PORT = int(os.environ.get("PORT", "8787"))

class QwenCorsProxyHandler(http.server.BaseHTTPRequestHandler):
    def _send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Authorization")

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors()
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length)
        auth = self.headers.get("Authorization", "")
        req = urllib.request.Request(
            TARGET_URL,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": auth
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                resp_data = resp.read()
                self.send_response(resp.status)
                self._send_cors()
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(resp_data)
        except urllib.error.HTTPError as e:
            err_data = e.read()
            self.send_response(e.code)
            self._send_cors()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(err_data)
        except Exception as e:
            self.send_response(502)
            self._send_cors()
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            self.wfile.write(f'{{"error": "{str(e)}"}}'.encode("utf-8"))

if __name__ == "__main__":
    print(f"[Music AI Studio] Qwen CORS Proxy running at http://127.0.0.1:{PORT}/v1/chat/completions")
    print(f"[Music AI Studio] Forwarding to: {TARGET_URL}")
    http.server.HTTPServer(("127.0.0.1", PORT), QwenCorsProxyHandler).serve_forever()
