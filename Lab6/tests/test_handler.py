"""Contract tests for lambda_handler, including negative and boundary cases."""
import json
from lambda_function import lambda_handler


def make_event(method, path, body=None, *, raw_body=None):
    return {
        "rawPath": path,
        "body": raw_body if raw_body is not None else (json.dumps(body) if body is not None else None),
        "requestContext": {"http": {"method": method}},
    }


def parse(event):
    result = lambda_handler(event, None)
    assert result["headers"]["Content-Type"] == "application/json"
    return result["statusCode"], json.loads(result["body"])


def test_time_returns_200_and_time():
    status, body = parse(make_event("GET", "/time"))
    assert status == 200
    assert "time" in body
    assert "server_time" in body


def test_echo_returns_message():
    status, body = parse(make_event("POST", "/echo", {"message": "hello"}))
    assert status == 200
    assert body == {"reply": "hello"}


def test_echo_1000_characters_boundary():
    value = "a" * 1000
    status, body = parse(make_event("POST", "/echo", {"message": value}))
    assert status == 200 and body["reply"] == value


def test_echo_1001_characters_rejected():
    status, _ = parse(make_event("POST", "/echo", {"message": "a" * 1001}))
    assert status == 400


def test_echo_missing_message_rejected():
    status, _ = parse(make_event("POST", "/echo", {}))
    assert status == 400


def test_echo_empty_message_rejected():
    status, _ = parse(make_event("POST", "/echo", {"message": "  "}))
    assert status == 400


def test_echo_invalid_json_rejected():
    status, _ = parse(make_event("POST", "/echo", raw_body="{invalid"))
    assert status == 400


def test_echo_array_rejected():
    status, _ = parse(make_event("POST", "/echo", []))
    assert status == 400


def test_unknown_path_returns_404():
    status, _ = parse(make_event("GET", "/missing"))
    assert status == 404


def test_wrong_method_returns_405():
    status, _ = parse(make_event("GET", "/echo"))
    assert status == 405

def test_intentional_failure():
    assert 1 == 2, "Intentional failure to verify CI pipeline"
