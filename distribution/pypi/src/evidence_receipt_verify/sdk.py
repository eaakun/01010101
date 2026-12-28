"""Small SDK surface over the offline verifier core."""
from __future__ import annotations

import hashlib
from typing import Any, Dict

from . import _verifier

# Error recovery signpost (chain126): the route onward rides in
# every error return, mirroring the site error envelope.
RECOVERY = {
    "schema": "error-recovery/1",
    "missing_evidence": "The exact result object and its "
                        "receipt.jws, unmodified.",
    "get_check_endpoint": "https://01010101.ai/api/verify-receipt",
    "result_proves": "Signature validity and digest equality.",
    "result_does_not_prove": "That the content is true or "
                             "complete.",
    "receipt_production": "A fresh GET check call returns a new "
                          "signed receipt.",
    "recovery_index": "https://tools.01010101.ai/api/recovery",
}


def verify_receipt_jws(jws: str) -> Dict[str, Any]:
    """Signature and claims only; result digest stays unchecked."""
    ok, claims = _verifier.verify_jws(jws)
    if not ok:
        return {"signature_valid": False,
                "result_matches": None,
                "error": claims.get("error",
                                    "verification_failed"),
                "recovery": RECOVERY}
    return {"signature_valid": True, "result_matches": None,
            "claims": claims,
            "statement": "The signature proves that 01010101.ai "
                         "output exactly that content at the "
                         "stated time; it carries no claim that "
                         "the content is true, correct or "
                         "complete."}


def verify_result_object(result: Dict[str, Any]) -> Dict[str, Any]:
    """Signature, claims and the result digest, fully offline."""
    if not isinstance(result, dict):
        return {"signature_valid": False, "result_matches": False,
                "error": "result_must_be_object",
                "recovery": RECOVERY}
    receipt = result.get("receipt")
    jws = receipt.get("jws") if isinstance(receipt, dict) else None
    if not isinstance(jws, str) or not jws:
        return {"signature_valid": False, "result_matches": False,
                "error": "no_receipt_jws", "recovery": RECOVERY}
    ok, claims = _verifier.verify_jws(jws)
    if not ok:
        return {"signature_valid": False, "result_matches": False,
                "error": claims.get("error",
                                    "verification_failed"),
                "recovery": RECOVERY}
    redacted = tuple(f for f in claims.get("redacted_fields") or []
                     if isinstance(f, str))
    digest = hashlib.sha256(_verifier.canonicalize(
        _verifier.digest_body(result, redacted))).hexdigest()
    return {"signature_valid": True,
            "result_matches": digest == claims.get("result_sha256"),
            "result_digest": digest, "claims": claims}
