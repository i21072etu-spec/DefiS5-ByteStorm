"""Tiny JSON client for the principal app's REST API (stdlib only).

Errors: 404 -> NotFound, 400 -> Invalid (French message of the API when present),
timeout / connection error / 5xx / non-JSON answer -> Unavailable (HTTP 503 screen).
Adapters call `client.request(...)` through the module so tests can mock it.
"""

import json
import urllib.error
import urllib.request
from urllib.parse import urlencode

from django.conf import settings

from explorer.services import Invalid, NotFound, Unavailable

USER_AGENT = "namib-terminal/1.0"


def base_url() -> str:
    return getattr(settings, "PRINCIPAL_API_URL", "http://127.0.0.1:8000/api").rstrip("/")


def _decode(raw: bytes):
    try:
        return json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return None


def error_message(payload) -> str:
    """First readable message of a DRF error body: {"erreur": ...}, {"detail": ...},
    {"champ": ["..."]} or ["..."]."""
    if isinstance(payload, str):
        return payload
    if isinstance(payload, list):
        return next((m for m in (error_message(p) for p in payload) if m), "")
    if isinstance(payload, dict):
        for key in ("erreur", "detail", "error", "non_field_errors"):
            if payload.get(key):
                return error_message(payload[key])
        for key, value in payload.items():
            msg = error_message(value)
            if msg:
                return f"{key} : {msg}"
    return ""


def request(method: str, path: str, body=None, params=None):
    """`path` is relative to PRINCIPAL_API_URL, with its trailing slash (e.g. "taches/3/")."""
    url = f"{base_url()}/{path.lstrip('/')}"
    if params:
        url += "?" + urlencode(params)
    headers = {"Accept": "application/json", "User-Agent": USER_AGENT}
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"
    host = getattr(settings, "PRINCIPAL_API_HOST", "")
    if host:
        headers["Host"] = host
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    timeout = getattr(settings, "PRINCIPAL_API_TIMEOUT", 3)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
    except urllib.error.HTTPError as exc:
        payload = _decode(exc.read() or b"null")
        if exc.code == 404:
            raise NotFound(error_message(payload) or "Introuvable sur l'application principale") from None
        if exc.code == 400:
            raise Invalid(error_message(payload)
                          or "Requête refusée par l'application principale") from None
        raise Unavailable(f"Service principal injoignable (HTTP {exc.code})") from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise Unavailable(f"Service principal injoignable ({exc})") from None
    if not raw:
        return None
    payload = _decode(raw)
    if payload is None:
        raise Unavailable("Service principal injoignable (réponse illisible)")
    return payload


def get(path: str, **params):
    return request("GET", path, params=params or None)


def post(path: str, body=None):
    return request("POST", path, body={} if body is None else body)


def patch(path: str, body):
    return request("PATCH", path, body=body)
