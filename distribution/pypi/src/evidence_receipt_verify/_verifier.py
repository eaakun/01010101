#!/usr/bin/env python3
"""Offline verifier for 01010101.ai signed receipts. No network.

Usage:
    python3 verify-offline.py result.json
    python3 verify-offline.py --jws <receipt.jws>

The first form takes a complete check result (the JSON object that
carries receipt.jws), verifies the Ed25519 signature, recomputes the
result digest and compares it with the signed result_sha256 claim.
The second form verifies signature and claims only; without the
result body the digest cannot be recomputed, and the output says so
(result_matches: not_checked) instead of guessing.

Output lines are machine-readable. Exit code 0 means the signature
is valid and, when a result was given, the result matches; 1 means
verification failed (tampered, wrong key, wrong issuer, malformed
JWS); 2 means the input could not be read as asked (usage error).

Standard library only; this script makes no network calls and reads
only the file named on the command line. The Ed25519 verification
below is a compact pure-Python implementation rewritten from the
RFC 8032 reference algorithm (extended coordinates, small-order
points refused); the canonical form is the RFC 8785 subset the
signer uses, with the same digest rule as the server: remove
receipt, evidence_pack.receipt, any top-level fields named in the
claims' redacted_fields, and the unsigned annotation fields
ignored_fields / did_you_mean / takeaway; keep every other field,
including next_action. Removing next_action, or keeping takeaway,
makes the recomputed hash mismatch a genuine receipt.

What a valid signature means, and only this: 01010101.ai output
exactly this content at the stated time. It does not certify that
the content is true, correct or complete, and it is not an
endorsement of any subject named in it.

Key rotation sync point: PUBLIC_KEY below is the current key, the
same kid + x as the JWKS at https://01010101.ai/.well-known/jwks.json
and the copy embedded in agent-onboarding.md section 9 /
agent-onboarding/verify.md. On rotation this constant, those copies
and the JWKS are updated in the same commit; a receipt whose kid
does not name the embedded key is refused here (fetch the current
script or verify against the JWKS, which also lists retired keys).
"""

import base64
import hashlib
import json
import math
import re
import sys
from datetime import datetime, timedelta, timezone

ISSUER = "https://01010101.ai"
PUBLIC_KEY = {
    "kty": "OKP",
    "crv": "Ed25519",
    "x": "4hV137sOsqP9ITd9vzZr6UgL_aL-WKJONzHKQuIPvyw",
    "kid": "2026-12-19-1",
    "use": "sig",
    "alg": "EdDSA",
    "created_at": "2026-12-19",
}
UNSIGNED_ANNOTATION_FIELDS = ("ignored_fields", "did_you_mean", "takeaway")

# ---------------------------------------------------------------------------
# RFC 8785 canonical JSON (the subset the signer emits)
# ---------------------------------------------------------------------------

def _canonical_string(value):
    out = ['"']
    for ch in value:
        code = ord(ch)
        if ch == '"':
            out.append('\\"')
        elif ch == "\\":
            out.append("\\\\")
        elif ch == "\b":
            out.append("\\b")
        elif ch == "\f":
            out.append("\\f")
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif code < 0x20:
            out.append("\\u%04x" % code)
        elif 0xD800 <= code <= 0xDFFF:
            raise ValueError("lone surrogate is not valid I-JSON")
        else:
            out.append(ch)
    out.append('"')
    return "".join(out)


def _canonical_number(value):
    """JS Number::toString semantics, as RFC 8785 3.2.2.3 requires."""
    if math.isnan(value) or math.isinf(value):
        raise ValueError("non-finite number is not valid I-JSON")
    if value == 0:
        return "0"
    sign = "-" if value < 0 else ""
    text = repr(abs(value))
    if "e" in text or "E" in text:
        mantissa, exponent = text.lower().split("e")
        exponent = int(exponent)
    else:
        mantissa, exponent = text, 0
    if "." in mantissa:
        int_part, frac_part = mantissa.split(".")
    else:
        int_part, frac_part = mantissa, ""
    digits = (int_part + frac_part).lstrip("0")
    point = len(int_part) + exponent
    while digits and digits.endswith("0"):
        digits = digits[:-1]
    if not digits:
        return "0"
    raw = int_part + frac_part
    leading = len(raw) - len(raw.lstrip("0"))
    point -= leading
    k = len(digits)
    if k <= point <= 21:
        return sign + digits + "0" * (point - k)
    if 0 < point <= 21:
        return sign + digits[:point] + "." + digits[point:]
    if -6 < point <= 0:
        return sign + "0." + "0" * (-point) + digits
    exp = point - 1
    mant = digits if k == 1 else digits[0] + "." + digits[1:]
    return sign + mant + "e" + ("+" if exp >= 0 else "-") + str(abs(exp))


def canonicalize(value):
    """Serialize a JSON value per RFC 8785, returned as UTF-8 bytes."""
    if value is None:
        return b"null"
    if value is True:
        return b"true"
    if value is False:
        return b"false"
    if isinstance(value, int):
        if abs(value) > 2**53:
            return _canonical_number(float(value)).encode("utf-8")
        return str(value).encode("utf-8")
    if isinstance(value, float):
        return _canonical_number(value).encode("utf-8")
    if isinstance(value, str):
        return _canonical_string(value).encode("utf-8")
    if isinstance(value, (list, tuple)):
        return b"[" + b",".join(canonicalize(v) for v in value) + b"]"
    if isinstance(value, dict):
        for key in value:
            if not isinstance(key, str):
                raise ValueError("object keys must be strings")
        # RFC 8785: sort by UTF-16 code units of the key.
        keys = sorted(
            value, key=lambda s: s.encode("utf-16-be", "surrogatepass"))
        return b"{" + b",".join(
            _canonical_string(key).encode("utf-8") + b":"
            + canonicalize(value[key]) for key in keys) + b"}"
    raise ValueError("unsupported type for canonicalization: %r"
                     % type(value))


# ---------------------------------------------------------------------------
# Ed25519 verification (RFC 8032 reference algorithm, rewritten)
# ---------------------------------------------------------------------------

_Q = 2**255 - 19
_L = 2**252 + 27742317777372353535851937790883648493
_D = (-121665 * pow(121666, _Q - 2, _Q)) % _Q
_I = pow(2, (_Q - 1) // 4, _Q)


def _xrecover(y):
    xx = (y * y - 1) * pow(_D * y * y + 1, _Q - 2, _Q) % _Q
    x = pow(xx, (_Q + 3) // 8, _Q)
    if (x * x - xx) % _Q != 0:
        x = (x * _I) % _Q
    if x % 2 != 0:
        x = _Q - x
    return x


_BY = (4 * pow(5, _Q - 2, _Q)) % _Q
_BX = _xrecover(_BY)
_IDENTITY = (0, 1, 1, 0)
_BASE = (_BX, _BY, 1, (_BX * _BY) % _Q)


def _point_add(p, q):
    a = (p[1] - p[0]) * (q[1] - q[0]) % _Q
    b = (p[1] + p[0]) * (q[1] + q[0]) % _Q
    c = 2 * _D * p[3] * q[3] % _Q
    d = 2 * p[2] * q[2] % _Q
    e, f, g, h = (b - a) % _Q, (d - c) % _Q, (d + c) % _Q, (b + a) % _Q
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)


def _point_double(p):
    a = p[0] * p[0] % _Q
    b = p[1] * p[1] % _Q
    c = 2 * p[2] * p[2] % _Q
    d = (-a) % _Q
    e = ((p[0] + p[1]) ** 2 - a - b) % _Q
    g = (d + b) % _Q
    f = (g - c) % _Q
    h = (d - b) % _Q
    return (e * f % _Q, g * h % _Q, f * g % _Q, e * h % _Q)


def _scalarmult(point, scalar):
    result = _IDENTITY
    addend = point
    for bit in range(256):
        if (scalar >> bit) & 1:
            result = _point_add(result, addend)
        addend = _point_double(addend)
    return result


def _decode_point(data):
    if len(data) != 32:
        raise ValueError("encoded point must be 32 bytes")
    y = int.from_bytes(data, "little") & (2**255 - 1)
    sign = (data[31] >> 7) & 1
    if y >= _Q:
        raise ValueError("encoded y out of range")
    x = _xrecover(y)
    if x & 1 != sign:
        x = _Q - x
    if x == 0 and sign:
        raise ValueError("invalid encoded point")
    return (x, y, 1, (x * y) % _Q)


def _points_equal(p, q):
    return (p[0] * q[2] - q[0] * p[2]) % _Q == 0 and \
        (p[1] * q[2] - q[1] * p[2]) % _Q == 0


def ed25519_verify(public, message, signature):
    try:
        if len(public) != 32 or len(signature) != 64:
            return False
        a_point = _decode_point(public)
        r_point = _decode_point(signature[:32])
        s = int.from_bytes(signature[32:], "little")
        if s >= _L:
            return False
        if _points_equal(_scalarmult(a_point, 8), _IDENTITY) or \
                _points_equal(_scalarmult(r_point, 8), _IDENTITY):
            return False
        k = int.from_bytes(
            hashlib.sha512(signature[:32] + public + message).digest(),
            "little") % _L
        return _points_equal(
            _scalarmult(_BASE, s),
            _point_add(r_point, _scalarmult(a_point, k)))
    except (ValueError, ArithmeticError):
        return False


# ---------------------------------------------------------------------------
# JWS (compact, alg EdDSA) and the receipt digest rule
# ---------------------------------------------------------------------------

_B64URL_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _b64url(data):
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(text):
    """Strict unpadded base64url: one accepted encoding per JWS."""
    if not isinstance(text, str) or not text:
        raise ValueError("empty base64url segment")
    if not _B64URL_RE.match(text) or len(text) % 4 == 1:
        raise ValueError("not unpadded base64url")
    padded = text + "=" * (-len(text) % 4)
    decoded = base64.b64decode(
        padded.translate(str.maketrans("-_", "+/")).encode("ascii"),
        validate=True)
    if _b64url(decoded) != text:
        raise ValueError("non-canonical base64url")
    return decoded


def _json_no_duplicates(raw):
    def hook(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate JSON object key")
            obj[key] = value
        return obj
    return json.loads(raw, object_pairs_hook=hook)


def verify_jws(jws):
    """(ok, claims | {"error": ...}) against the embedded key only.

    alg is pinned to EdDSA, typ to JWS, the header may carry only
    alg/kid/typ (key material never comes from the token), and kid
    must name the embedded key exactly.
    """
    try:
        if not isinstance(jws, str):
            return False, {"error": "malformed_jws"}
        parts = jws.split(".")
        if len(parts) != 3:
            return False, {"error": "jws_must_have_three_segments"}
        header = _json_no_duplicates(_b64url_decode(parts[0]))
        claims = _json_no_duplicates(_b64url_decode(parts[1]))
        signature = _b64url_decode(parts[2])
        if not isinstance(header, dict) or header.get("alg") != "EdDSA":
            return False, {"error": "unsupported_alg"}
        if set(header) - {"alg", "kid", "typ"}:
            return False, {"error": "unsupported_header"}
        if header.get("typ") != "JWS":
            return False, {"error": "unsupported_typ"}
        if not isinstance(claims, dict):
            return False, {"error": "claims_must_be_object"}
        if header.get("kid") != PUBLIC_KEY["kid"]:
            return False, {"error": "unknown_kid"}
        if claims.get("iss") != ISSUER:
            return False, {"error": "unexpected_issuer"}
        public = _b64url_decode(PUBLIC_KEY["x"])
        signing_input = (parts[0] + "." + parts[1]).encode("ascii")
        if not ed25519_verify(public, signing_input, signature):
            return False, {"error": "signature_verification_failed"}
        return True, claims
    except Exception:
        return False, {"error": "malformed_jws"}


def digest_body(payload, redact_fields=()):
    """The exact object the receipt digest covers (server rule)."""
    body = {k: v for k, v in payload.items()
            if k != "receipt" and k not in redact_fields
            and k not in UNSIGNED_ANNOTATION_FIELDS}
    pack = body.get("evidence_pack")
    if isinstance(pack, dict) and "receipt" in pack:
        body["evidence_pack"] = {
            k: v for k, v in pack.items() if k != "receipt"}
    return body


def _bool(value):
    return "true" if value else "false"


STALE_HOURS = {
    "check_email_auth": 24, "check_security_headers": 6,
    "check_package": 24, "check_link_signals": 24,
    "check_dns_security": 24, "check_oidc_discovery": 24,
    "check_passkey_readiness": 24, "check_domain_squatting": 24,
    "check_dependency_vulns": 24, "check_password_exposure": 24,
}


def _parse_time(value):
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(
        tzinfo=timezone.utc)


def stale_state(claims):
    """(stale, stale_after) from signed claim or iat+window."""
    parsed = _parse_time(claims.get("stale_after"))
    if parsed is None:
        issued = _parse_time(claims.get("iat"))
        hours = STALE_HOURS.get(claims.get("tool"))
        if issued is not None and hours is not None:
            parsed = issued + timedelta(hours=hours)
    if parsed is None:
        return None, None
    return datetime.now(timezone.utc) > parsed, parsed.astimezone(
        timezone.utc).replace(microsecond=0).isoformat().replace(
            "+00:00", "Z")


def main(argv):
    args = argv[1:]
    result = None
    if len(args) == 2 and args[0] == "--jws":
        jws = args[1]
    elif len(args) == 1 and not args[0].startswith("-"):
        try:
            with open(args[0], "r", encoding="utf-8") as handle:
                result = _json_no_duplicates(
                    handle.read().encode("utf-8"))
        except (OSError, ValueError) as exc:
            print("error: cannot read result JSON: %s" % exc)
            return 2
        if not isinstance(result, dict):
            print("error: result JSON must be an object")
            return 2
        receipt = result.get("receipt")
        jws = receipt.get("jws") if isinstance(receipt, dict) else None
        if not isinstance(jws, str) or not jws:
            print("signature_valid: false")
            print("result_matches: false")
            print("error: no receipt.jws in the result "
                  "(unsigned receipt or not a check result)")
            return 1
    else:
        print("usage: python3 verify-offline.py result.json")
        print("       python3 verify-offline.py --jws <receipt.jws>")
        return 2

    ok, claims = verify_jws(jws)
    if ok and result is None:
        print("verification_warning: READ FIRST: the result "
              "digest was NOT recomputed in this form, so "
              "signature_valid covers the signed claims only; "
              "do not cite it as a verified result.")
    if ok:
        stale, stale_after = stale_state(claims)
        if stale is True:
            print("verification_warning: STALE: this receipt "
                  "is past its stale_after time; it still "
                  "verifies as evidence of what was output "
                  "then, but must not be cited as current.")
        print("stale: " + ("unknown" if stale is None
                           else _bool(stale)))
        if stale_after:
            print("stale_after: " + stale_after)
    print("signature_valid: " + _bool(ok))
    if not ok:
        if result is not None:
            print("result_matches: false")
        else:
            print("result_matches: not_checked")
        print("error: " + str(claims.get("error",
                                         "verification_failed")))
        return 1
    for field in ("tool", "rule_version", "iat", "result_sha256"):
        if isinstance(claims.get(field), str):
            print("%s: %s" % (field, claims[field]))
    if result is None:
        print("result_matches: not_checked")
        return 0
    redacted = tuple(f for f in claims.get("redacted_fields") or []
                     if isinstance(f, str))
    digest = hashlib.sha256(
        canonicalize(digest_body(result, redacted))).hexdigest()
    matches = digest == claims.get("result_sha256")
    print("result_digest: " + digest)
    print("result_matches: " + _bool(matches))
    if not matches:
        print("verification_warning: DO NOT cite "
              "signature_valid as verified: result_matches is "
              "false, so this result is not the output the "
              "receipt signed.")
    return 0 if matches else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
