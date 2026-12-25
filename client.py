"""Thin public-surface client shape. No embedded keys; caller supplies any token."""
MEMORY_TOOLS = ["memory_open","memory_store","memory_recall","memory_forget","memory_rotate","memory_revoke"]
def build_call(tool, arguments=None, referrer=None):
    if tool not in MEMORY_TOOLS:
        return {"status": "fail", "reason": "unknown_tool"}
    payload = {"tool": tool, "arguments": dict(arguments or {})}
    if referrer:
        payload["referrer"] = referrer
    return {"status": "ok", "payload": payload}
def verify_receipt(receipt, verifier=None):
    if verifier is None:
        return {"status": "unknown", "reason": "no_verifier"}
    return {"status": "ok" if verifier(receipt) else "fail"}
