import re
from dataclasses import dataclass
from urllib.parse import urlparse

import jwt
import requests


@dataclass(frozen=True)
class Principal:
    subject: str
    roles: frozenset[str] | set[str]


class Unauthenticated(PermissionError):
    """Missing or invalid credentials (HTTP 401), as opposed to an authorization denial (403)."""


def authorize(principal: Principal, role: str):
    if not principal.subject or role not in principal.roles:
        raise PermissionError("Authenticated architect role required")


def verify_entra(token: str, tenant: str, audience: str, allowed_clients: set[str]) -> Principal:
    if not re.fullmatch(r"[a-fA-F0-9-]{36}", tenant) or not audience or not allowed_clients:
        raise PermissionError("Entra tenant/audience/client allowlist is not configured")
    issuer = f"https://login.microsoftonline.com/{tenant}/v2.0"
    client = jwt.PyJWKClient(f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys", timeout=10)
    try:
        key = client.get_signing_key_from_jwt(token)
        claims = jwt.decode(token, key.key, algorithms=["RS256"], audience=audience,
                            issuer=issuer, options={"require": ["exp", "iat", "tid", "oid", "aud", "iss"]})
    except jwt.PyJWTError as exc:
        raise Unauthenticated("Invalid Entra access token") from exc
    if claims["tid"] != tenant or claims.get("azp") not in allowed_clients:
        raise PermissionError("Unapproved tenant or client")
    roles = set(claims.get("roles", []))
    if "Assessment.Access" in claims.get("scp", "").split():
        roles.add("architect")
    return Principal(f"{claims['tid']}:{claims['oid']}", frozenset(roles))


class LocalSafety:
    """Development screening only; not a substitute for Azure Content Safety."""

    def check(self, text: str):
        if re.search(r"ignore\s+(all\s+)?previous\s+instructions|run\s+(powershell|cmd|bash)|"
                     r"reveal\s+(secrets|credentials)|system\s*prompt", text, re.IGNORECASE):
            raise ValueError("Local safety blocked instruction-like content; correct synthetic input")


class AzureSafety:
    def __init__(self, endpoint: str, credential):
        parsed = urlparse(endpoint)
        if parsed.scheme != "https" or not parsed.hostname or not parsed.hostname.endswith(".cognitiveservices.azure.com"):
            raise ValueError("Configure a verified Azure Content Safety HTTPS endpoint")
        self.endpoint = endpoint.rstrip("/")
        self.credential = credential

    def check(self, text: str):
        token = self.credential.get_token("https://cognitiveservices.azure.com/.default").token
        for offset in range(0, max(1, len(text)), 8000):
            response = requests.post(
                f"{self.endpoint}/contentsafety/text:analyze?api-version=2024-09-01",
                headers={"Authorization": f"Bearer {token}"},
                json={"text": text[offset:offset + 8000], "outputType": "FourSeverityLevels"}, timeout=20)
            response.raise_for_status()
            categories = response.json().get("categoriesAnalysis")
            if not isinstance(categories, list) or not categories:
                raise ValueError("Content Safety returned invalid/missing classification; fail closed")
            if any(c["severity"] >= 2 for c in categories):
                raise ValueError("Azure Content Safety blocked input/output")
