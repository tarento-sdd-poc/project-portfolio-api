"""TSK-W1-03: token format, verification and the mint command."""
import base64
import hashlib
import hmac
import json
import subprocess
import sys
import time

import pytest

from portfolio.auth import HmacIdentityVerifier, InvalidToken, mint_token

KEY = "test-key"


def b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def test_token_has_spec_form():
    tok = mint_token("alice", KEY)
    payload_b64, sig_b64 = tok.split(".")
    pad = lambda s: s + "=" * (-len(s) % 4)
    payload = base64.urlsafe_b64decode(pad(payload_b64))
    assert set(json.loads(payload)) == {"sub", "exp"}
    expected = hmac.new(KEY.encode(), payload, hashlib.sha256).digest()
    assert base64.urlsafe_b64decode(pad(sig_b64)) == expected


def test_valid_token_returns_identity():
    assert HmacIdentityVerifier(KEY).verify(mint_token("alice", KEY)) == "alice"


def test_wrong_signature_refused():
    tok = mint_token("alice", "other-key")
    with pytest.raises(InvalidToken):
        HmacIdentityVerifier(KEY).verify(tok)


def test_expired_refused():
    tok = mint_token("alice", KEY, ttl_s=-5)
    with pytest.raises(InvalidToken):
        HmacIdentityVerifier(KEY).verify(tok)


def test_tampered_payload_refused():
    tok = mint_token("alice", KEY)
    _, sig = tok.split(".")
    forged = b64(json.dumps({"sub": "mallory", "exp": time.time() + 999}).encode())
    with pytest.raises(InvalidToken):
        HmacIdentityVerifier(KEY).verify(f"{forged}.{sig}")


@pytest.mark.parametrize("bad", ["", "abc", "a.b.c", ".", "!!.!!"])
def test_malformed_refused(bad):
    with pytest.raises(InvalidToken):
        HmacIdentityVerifier(KEY).verify(bad)


def test_mint_command_prints_valid_token():
    out = subprocess.run(
        [sys.executable, "-m", "portfolio.auth", "mint", "alice"],
        capture_output=True, text=True, check=True, env={"AUTH_TOKEN_KEY": KEY, "PATH": ""},
    ).stdout.strip()
    assert HmacIdentityVerifier(KEY).verify(out) == "alice"
