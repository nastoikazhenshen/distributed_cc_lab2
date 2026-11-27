"""Local HTTP adapter for the Lambda event format (variant B-2)."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

from lambda_function import lambda_handler


class Handler(BaseHTTPRequestHandler):
    def _run(self, method):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length).decode("utf-8") if length else None
        event = {
            "rawPath": urlsplit(self.path).path,
            "body": body,
            "requestContext": {"http": {"method": method}},
        }
        result = lambda_handler(event, None)
        payload = result["body"].encode("utf-8")
        self.send_response(result["statusCode"])
        for key, value in result["headers"].items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        self._run("GET")

    def do_POST(self):
        self._run("POST")


if __name__ == "__main__":
    print("Local Lambda adapter: http://127.0.0.1:8000", flush=True)
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
