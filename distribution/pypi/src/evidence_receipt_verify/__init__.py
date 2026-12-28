"""Offline verification of 01010101.ai signed evidence receipts.

The verifier core in ``_verifier`` is byte-identical to the script
served at https://01010101.ai/verify-offline.py; a test in the
source tree holds the two copies equal so the package and the
served script state the same hash rule and the same embedded key.
Standard library only; no network calls exist in this package.
"""
from ._verifier import (ISSUER, PUBLIC_KEY, canonicalize,
                        digest_body, main, verify_jws)
from .sdk import verify_receipt_jws, verify_result_object

__version__ = "0.1.1"
__all__ = ["ISSUER", "PUBLIC_KEY", "canonicalize", "digest_body",
           "main", "verify_jws", "verify_receipt_jws",
           "verify_result_object", "__version__"]
