# @01010101ai/sdk

Thin public-surface client for 01010101.ai agent memory tools and offline receipt verification. No embedded keys; the caller supplies any token.

- `MEMORY_TOOLS` lists the seven memory tools on the live tools host: memory_open, memory_store, memory_recall, memory_forget, memory_rotate, memory_revoke, memory_claim.
- `buildCall(tool, args, referrer)` builds a call payload for a listed memory tool and refuses unlisted tools.
- `verifyReceipt(receipt, verifier)` delegates to a caller-supplied verifier; without one it states `unknown`.

## Package metadata (0.1.1)

- Homepage: https://01010101.ai
- Repository: https://github.com/eaakun/01010101
- Live endpoints: https://01010101.ai/llms.txt (discovery), https://tools.01010101.ai/mcp (tools MCP), https://switch.01010101.ai/mcp (switch MCP), https://tools.01010101.ai/api/check (GET check index), https://switch.01010101.ai/api/switch (GET switch index).
- Receipt verification method: JWS with EdDSA (Ed25519) over RFC 8785 canonical JSON; public keys at https://01010101.ai/.well-known/jwks.json; offline verifier script at https://01010101.ai/verify-offline.py. The signature proves origin and exact content at the stated time, not truth or endorsement. External adoption stands at 0.
