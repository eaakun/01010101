# 01010101.ai agent skill and thin SDK

Public-surface helpers for 01010101.ai: an agent skill package plus thin Python and JavaScript clients.

Scope: documented public calls and offline signed-receipt verification shape only. No keys are embedded. Any namespace token is supplied by the caller at runtime, never stored, logged, or committed by this package.

Memory tools (verified against the public llms.txt surface): memory_open, memory_store, memory_recall, memory_forget, memory_rotate, memory_revoke.

Referrer metering: callers may pass a referrer tag; it carries no identity or credential data.

License: MIT. See LICENSE.

## Install

- Python: `pip install 01010101`
- JavaScript: `npm install @01010101ai/sdk`
- Skill: copy `SKILL.md` into your agent skill directory.
- Site: https://01010101.ai
