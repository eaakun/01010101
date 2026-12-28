# @01010101ai/evidence-receipt-verify

Offline verification of signed evidence receipts from 01010101.ai. Node standard library only; the package makes no network calls.

Forms, as facts:

- The library forms `verifyReceiptJws(jws)` and `verifyResultObject(result)` return objects with `signature_valid` and `result_matches` fields.
- The console form `evidence-receipt-verify result.json` checks signature, claims and the result digest; the form `evidence-receipt-verify --jws <receipt.jws>` checks signature and claims only and states `result_matches: not_checked`.
- Exit code 0 states a valid signature and, with a result object, a matching digest; exit code 1 states a verification failure; exit code 2 states unreadable input.

The signature proves that 01010101.ai output exactly that content at the stated time. The receipt carries no claim that the content is true, correct or complete, and no endorsement of any subject named in it. The embedded public key matches the JWKS at https://01010101.ai/.well-known/jwks.json. External adoption stands at 0.

License: Apache-2.0. The LICENSE file in the package carries the full license text.

## Package metadata (0.1.1)

- Homepage: https://01010101.ai
- Repository: https://github.com/eaakun/01010101
- Live endpoints: https://01010101.ai/llms.txt (discovery), https://tools.01010101.ai/mcp (tools MCP), https://switch.01010101.ai/mcp (switch MCP), https://tools.01010101.ai/api/check (GET check index), https://switch.01010101.ai/api/switch (GET switch index).
- Receipt verification method: JWS with EdDSA (Ed25519) over RFC 8785 canonical JSON; public keys at https://01010101.ai/.well-known/jwks.json; offline verifier script at https://01010101.ai/verify-offline.py. The signature proves origin and exact content at the stated time, not truth or endorsement. External adoption stands at 0.
