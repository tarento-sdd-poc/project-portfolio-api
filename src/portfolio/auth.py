"""IdentityVerifier seam with HMAC tokens for the POC (SDC-04).

Token: base64url(payload).base64url(HMAC-SHA256(payload, AUTH_TOKEN_KEY)), payload {sub, exp}.
"""
import base64
import binascii
import hashlib
import hmac
import json
import sys
import time
from typing import Protocol

from fastapi import Request

from portfolio.config import load_settings
from portfolio.errors import ApiError


class InvalidToken(Exception):
    pass


class IdentityVerifier(Protocol):
    def verify(self, token: str) -> str: ...


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _unb64(s: str) -> bytes:
    try:
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    except (binascii.Error, ValueError) as e:
        raise InvalidToken("malformed") from e


def _sign(payload: bytes, key: str) -> bytes:
    return hmac.new(key.encode(), payload, hashlib.sha256).digest()


def mint_token(identity: str, key: str, ttl_s: int = 3600) -> str:
    payload = json.dumps({"sub": identity, "exp": time.time() + ttl_s}).encode()
    return f"{_b64(payload)}.{_b64(_sign(payload, key))}"


class HmacIdentityVerifier:
    def __init__(self, key: str):
        self._key = key

    def verify(self, token: str) -> str:
        parts = token.split(".")
        if len(parts) != 2:
            raise InvalidToken("malformed")
        payload, sig = _unb64(parts[0]), _unb64(parts[1])
        if not hmac.compare_digest(sig, _sign(payload, self._key)):
            raise InvalidToken("bad signature")
        try:
            claims = json.loads(payload)
            sub, exp = claims["sub"], float(claims["exp"])
        except (ValueError, KeyError, TypeError) as e:
            raise InvalidToken("malformed") from e
        if not isinstance(sub, str) or not sub or exp <= time.time():
            raise InvalidToken("expired or empty")
        return sub


def _unauthenticated() -> ApiError:
    return ApiError(401, "unauthenticated", "authentication required", retryable=False)


def current_identity(request: Request) -> str:
    """Dependency: the verified directory identity, or 401."""
    verifier = getattr(request.app.state, "verifier", None)
    if verifier is None:
        key = load_settings().auth_token_key
        if not key:
            raise _unauthenticated()  # fail closed with no key
        verifier = HmacIdentityVerifier(key)
    scheme, _, token = request.headers.get("authorization", "").partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise _unauthenticated()
    try:
        return verifier.verify(token.strip())
    except InvalidToken:
        raise _unauthenticated() from None


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[1] != "mint":
        print("usage: python -m portfolio.auth mint <identity>", file=sys.stderr)
        return 2
    key = load_settings().auth_token_key
    if not key:
        print("AUTH_TOKEN_KEY is not set", file=sys.stderr)
        return 1
    print(mint_token(argv[2], key))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
