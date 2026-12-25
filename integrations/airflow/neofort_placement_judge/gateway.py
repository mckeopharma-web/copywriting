"""OpenAI-compatible REST adapter to the *existing* Airflow gateway only.

A dedicated Airflow Connection references the same verified base URL. It does
not create or select a different provider. No fallback, automatic retry or redirect.
"""
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request
import json
from .core import Blocked, canonical, require

MAX_BODY = 2 * 1024 * 1024
MAX_REPLY = 4 * 1024 * 1024

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None

def endpoint(base):
    p = urlsplit(base)
    require(p.scheme in ("https", "http") and p.netloc and not p.username and not p.password
            and not p.query and not p.fragment, "invalid gateway base URL")
    require(not p.path.endswith("/chat/completions"), "configure the gateway API base, not endpoint")
    return base.rstrip("/") + "/chat/completions"

def make_transport(*, existing_base, connection_base, api_token, timeout=90):
    require(isinstance(existing_base, str) and existing_base.strip(), "existing gateway not configured")
    require(isinstance(connection_base, str) and existing_base.rstrip("/") == connection_base.rstrip("/"),
            "connection does not reference the existing configured gateway")
    require(isinstance(api_token, str) and api_token, "gateway credential missing")
    url = endpoint(existing_base)
    require(type(timeout) is int and 1 <= timeout <= 120, "bounded gateway timeout required")
    opener = build_opener(NoRedirect())
    def send(payload):
        require("tools" not in payload and "tool_choice" not in payload, "tools are disabled")
        body = canonical(payload)
        require(len(body) <= MAX_BODY, "request size exceeds configured bound")
        request = Request(url, data=body, headers={"Content-Type": "application/json",
                           "Accept": "application/json", "Authorization": "Bearer " + api_token}, method="POST")
        try:
            with opener.open(request, timeout=timeout) as response:
                raw = response.read(MAX_REPLY + 1)
                require(len(raw) <= MAX_REPLY, "gateway response too large")
                require(response.status == 200, "gateway non-200 response")
            return json.loads(raw)
        except Exception as exc:
            # Never log credentials, URL query, remote error body or source data.
            raise Blocked("gateway invocation failed: " + type(exc).__name__) from None
    return send
