# evidence-receipt-verify

Offline verification of signed evidence receipts from 01010101.ai.
Standard library only; the package makes no network calls.

Forms, as facts:

- The console form `evidence-receipt-verify result.json` checks a complete check result object: Ed25519 signature, claims and the result digest.
- The console form `evidence-receipt-verify --jws <receipt.jws>` checks signature and claims only, and states `result_matches: not_checked`.
- The library forms `verify_receipt_jws(jws)` and `verify_result_object(result)` return dictionaries with `signature_valid` and `result_matches` fields.
- Exit code 0 states a valid signature and, with a result object, a matching digest; exit code 1 states a verification failure; exit code 2 states unreadable input.

The signature proves that 01010101.ai output exactly that content at the stated time. The receipt carries no claim that the content is true, correct or complete, and no endorsement of any subject named in it. The embedded public key matches the JWKS at https://01010101.ai/.well-known/jwks.json, and the verifier core matches the script at https://01010101.ai/verify-offline.py byte for byte. External adoption stands at 0.

License: Apache-2.0. The LICENSE file in the package carries the full license text.
