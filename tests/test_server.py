"""The face: model-name parsing and one real HTTP round trip.

The whole public surface is an OpenAI-compatible endpoint whose *model name*
encodes swarm size, so parsing is not cosmetic -- it is the API contract.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request

import pytest

from egregore.config import EgregoreConfig
from egregore.engine import Egregore
from egregore.providers import MockProvider
from egregore.server import MODEL_RE, EgregoreServer, parse_model_id, render_prompt

CONSTANT = "The socket is never closed before the retry loop starts."


@pytest.mark.parametrize("model,mode,agents", [
    ("zoth-egregore", "auto", None),
    ("egregore", "auto", None),
    ("zoth-egregore:auto", "auto", None),
    ("zoth-egregore:probe", "probe", None),
    ("zoth-egregore:max", "max", None),
    ("zoth-egregore:256", "fixed", 256),
    ("zoth-egregore:1000", "fixed", 1000),
    ("egregore:64", "fixed", 64),
    ("zoth-egregore-512", "fixed", 512),
    ("ZOTH-EGREGORE:128", "fixed", 128),
])
def test_parse_model_id(model, mode, agents):
    assert parse_model_id(model) == (mode, agents)


def test_unknown_model_names_do_not_raise():
    assert parse_model_id("gpt-4o") == ("auto", None)
    assert parse_model_id("") == ("auto", None)
    assert MODEL_RE.match("zoth-egregore:1000") is not None


def test_render_prompt_keeps_instructions_and_question():
    prompt = render_prompt([
        {"role": "system", "content": "answer in JSON"},
        {"role": "user", "content": "what broke?"},
    ])
    assert "answer in JSON" in prompt
    assert "what broke?" in prompt


def _engine(tmp_path):
    cfg = EgregoreConfig.from_env(
        cache_path=tmp_path / "cache.sqlite3",
        ledger_path=tmp_path / "ledger.jsonl",
        daily_path=tmp_path / "daily.json",
        cache_enabled=False,
    )
    return Egregore(MockProvider(responder=lambda m, msgs: CONSTANT), cfg)


def test_http_chat_completions_round_trip(tmp_path):
    cfg = _engine(tmp_path).cfg
    server = EgregoreServer(_engine(tmp_path), cfg)
    port = server.start_background(port=0)
    try:
        body = json.dumps({
            "model": "zoth-egregore:probe",
            "messages": [{"role": "user", "content": "why does the deploy fail?"}],
        }).encode()
        req = urllib.request.Request(
            f"http://127.0.0.1:{port}/v1/chat/completions",
            data=body, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=30) as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode())
        assert data["choices"][0]["message"]["content"].strip()
        assert data["object"] == "chat.completion"
        assert data["model"].startswith("zoth-egregore")
    finally:
        server.stop()


def test_http_models_endpoint_lists_the_face(tmp_path):
    eng = _engine(tmp_path)
    server = EgregoreServer(eng, eng.cfg)
    port = server.start_background(port=0)
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/models", timeout=30) as resp:
            data = json.loads(resp.read().decode())
        ids = [m.get("id") for m in data.get("data", [])]
        assert any(str(i).startswith("zoth-egregore") for i in ids), ids
    finally:
        server.stop()


def test_http_lenses_and_dashboard_endpoints(tmp_path):
    eng = _engine(tmp_path)
    server = EgregoreServer(eng, eng.cfg)
    port = server.start_background(port=0)
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/v1/egregore/lenses?n=8&seed=test", timeout=30) as resp:
            data = json.loads(resp.read().decode())
        assert data["count"] == 8
        assert data["product_size"] == 3456
        assert len(data["lenses"]) == 8
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=30) as html_resp:
            html = html_resp.read().decode()
        assert "E G R E G O R E" in html
        assert "Live Deliberation Console" in html
    finally:
        server.stop()


def _raw_request(port, method, path, headers, body=None):
    import http.client
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    try:
        conn.putrequest(method, path, skip_host=True)
        for k, v in headers.items():
            conn.putheader(k, v)
        try:
            conn.endheaders(body)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            # Server may legitimately reject oversized payloads with 413 and
            # close the socket before the client finishes streaming the body.
            pass
        resp = conn.getresponse()
        return (resp.status, dict(resp.getheaders()), resp.read())
    finally:
        conn.close()


def test_http_host_allowlist_and_cors_and_headers(tmp_path):
    eng = _engine(tmp_path)
    server = EgregoreServer(eng, eng.cfg)
    port = server.start_background(port=0)
    try:
        code, _, _ = _raw_request(port, "GET", "/health", {"Host": "evil.example.com"})
        assert code == 403
        code, _, _ = _raw_request(port, "POST", "/v1/chat/completions", {"Host": "169.254.169.254"})
        assert code == 403
        code, headers, body = _raw_request(port, "GET", "/health",
                                           {"Host": "127.0.0.1", "Origin": "http://127.0.0.1:3000"})
        assert code == 200
        assert headers.get("Access-Control-Allow-Origin") == "http://127.0.0.1:3000"
        assert headers.get("Vary") == "Origin"
        assert headers.get("X-Content-Type-Options") == "nosniff"
        assert headers.get("Referrer-Policy") == "no-referrer"
        assert "Python" not in headers.get("Server", "")
        _, headers, _ = _raw_request(port, "GET", "/health",
                                     {"Host": "127.0.0.1", "Origin": "https://evil.example.com"})
        assert "Access-Control-Allow-Origin" not in headers
        code, headers, _ = _raw_request(port, "OPTIONS", "/v1/chat/completions",
                                        {"Host": "127.0.0.1", "Origin": "http://127.0.0.1:3000"})
        assert code == 204
        assert headers.get("Access-Control-Allow-Origin") == "http://127.0.0.1:3000"
    finally:
        server.stop()


def test_http_body_guards_and_neutral_errors(tmp_path):
    eng = _engine(tmp_path)
    server = EgregoreServer(eng, eng.cfg)
    port = server.start_background(port=0)
    try:
        code, _, body = _raw_request(port, "POST", "/v1/chat/completions",
                                     {"Host": "127.0.0.1", "Content-Type": "application/json",
                                      "Content-Length": "7"}, body=b"{broken")
        assert code == 400
        assert b"malformed json" in body
        assert b"Traceback" not in body
        big = b'{"model":"x","messages":[]}' + b" " * (2 * 1024 * 1024)
        code, _, body = _raw_request(port, "POST", "/v1/chat/completions",
                                     {"Host": "127.0.0.1", "Content-Type": "application/json",
                                      "Content-Length": str(len(big))}, body=big)
        assert code == 413
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=5) as r:
            assert r.status == 200
        code, _, _ = _raw_request(port, "GET", "/v1/egregore/lenses?n=nope&seed=x",
                                  {"Host": "127.0.0.1"})
        assert code == 200
        code, _, body = _raw_request(port, "POST", "/v1/egregore/run",
                                     {"Host": "127.0.0.1", "Content-Type": "application/json",
                                      "Content-Length": "2"}, body=b"{}")
        assert code == 400
        probe = b'{"prompt":"hi","agents":"many"}'
        code, _, body = _raw_request(port, "POST", "/v1/egregore/run",
                                     {"Host": "127.0.0.1", "Content-Type": "application/json",
                                      "Content-Length": str(len(probe))}, body=probe)
        assert code == 400
        assert b"invalid agents" in body
    finally:
        server.stop()
