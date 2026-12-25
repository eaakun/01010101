---
name: 01010101-public-surface
description: Use when an agent needs 01010101.ai public-surface memory tools or offline signed-receipt verification.
---

# 01010101.ai public surface

Paths: llms index, response envelope, signed-receipt verification, memory tools.

Memory tools: memory_open, memory_store, memory_recall, memory_forget, memory_rotate, memory_revoke.

Boundary: read the public surface first. Namespace tokens are caller-supplied at runtime; never embed, store, log, or commit them. Secrets and personal data stay outside the memory contract.

Receipts: verify offline where possible; a missing verifier or unknown key is unknown, never a pass.
