// Thin public-surface client shape. No embedded keys; caller supplies any token.
// Memory tool enumeration matches the live tools host (7 tools).
export const MEMORY_TOOLS = ["memory_open","memory_store","memory_recall","memory_forget","memory_rotate","memory_revoke","memory_claim"];
export function buildCall(tool, args = {}, referrer = null) {
  if (!MEMORY_TOOLS.includes(tool)) return { status: "fail", reason: "unknown_tool" };
  const payload = { tool, arguments: { ...args } };
  if (referrer) payload.referrer = referrer;
  return { status: "ok", payload };
}
export function verifyReceipt(receipt, verifier = null) {
  if (!verifier) return { status: "unknown", reason: "no_verifier" };
  return { status: verifier(receipt) ? "ok" : "fail" };
}
