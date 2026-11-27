"""Lab 6 serverless echo/time endpoints, compatible with Lab 2 rules."""
import json
from datetime import datetime

MAX_MESSAGE_LEN = 1000


def response(status_code, payload):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }


def lambda_handler(event, context):
    if not isinstance(event, dict):
        return response(400, {"error": "invalid event"})

    http = event.get("requestContext") or {}
    if not isinstance(http, dict):
        http = {}
    http = http.get("http") or {}
    if not isinstance(http, dict):
        http = {}
    method = http.get("method")
    path = event.get("rawPath")

    if method == "GET" and path == "/time":
        now = datetime.now().isoformat(timespec="seconds")
        return response(200, {"time": now, "server_time": now})

    if method == "POST" and path == "/echo":
        try:
            data = json.loads(event.get("body") or "{}")
        except (json.JSONDecodeError, TypeError):
            return response(400, {"error": "invalid JSON"})
        if not isinstance(data, dict) or "message" not in data:
            return response(400, {"error": "field 'message' is required"})
        message = data["message"]
        if not isinstance(message, str) or not message.strip():
            return response(400, {"error": "field 'message' must be a non-empty string"})
        if len(message) > MAX_MESSAGE_LEN:
            return response(400, {"error": "field 'message' must be at most 1000 characters"})
        return response(200, {"reply": message})

    if path in ("/echo", "/time"):
        return response(405, {"error": "method not allowed"})
    return response(404, {"error": "not found"})
