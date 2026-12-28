"use strict";
/* Offline verifier for 01010101.ai signed evidence receipts.
 * Node standard library only; no network calls exist here.
 * The embedded public key matches the JWKS at
 * https://01010101.ai/.well-known/jwks.json and the Python
 * verifier at https://01010101.ai/verify-offline.py. */
const crypto = require("node:crypto");

const ISSUER = "https://01010101.ai";
const PUBLIC_KEY = {
  kty: "OKP",
  crv: "Ed25519",
  x: "4hV137sOsqP9ITd9vzZr6UgL_aL-WKJONzHKQuIPvyw",
  kid: "2026-12-19-1",
  use: "sig",
  alg: "EdDSA",
};
const RECOVERY = {
  schema: "error-recovery/1",
  missing_evidence: "The exact result object and its receipt.jws, unmodified.",
  get_check_endpoint: "https://01010101.ai/api/verify-receipt",
  result_proves: "Signature validity and digest equality.",
  result_does_not_prove: "That the content is true or complete.",
  receipt_production: "A fresh GET check call returns a new signed receipt.",
  recovery_index: "https://tools.01010101.ai/api/recovery",
};
const UNSIGNED = ["ignored_fields", "did_you_mean", "takeaway"];

function canonicalize(value) {
  if (value === null) return "null";
  if (typeof value === "boolean") return value ? "true" : "false";
  if (typeof value === "number") {
    if (!Number.isFinite(value)) throw new Error("non-finite number");
    return String(value === 0 ? 0 : value);
  }
  if (typeof value === "string") return JSON.stringify(value);
  if (Array.isArray(value)) {
    return "[" + value.map(canonicalize).join(",") + "]";
  }
  if (typeof value === "object") {
    const keys = Object.keys(value).sort();
    return "{" + keys.map(
      (k) => JSON.stringify(k) + ":" + canonicalize(value[k])
    ).join(",") + "}";
  }
  throw new Error("unsupported value");
}

function b64urlJson(segment) {
  return JSON.parse(Buffer.from(segment, "base64url").toString("utf8"));
}

function verifyJws(jws, publicKeyJwk) {
  const key = publicKeyJwk || PUBLIC_KEY;
  try {
    if (typeof jws !== "string") return { ok: false, error: "malformed_jws" };
    const parts = jws.split(".");
    if (parts.length !== 3) return { ok: false, error: "jws_must_have_three_segments" };
    const header = b64urlJson(parts[0]);
    const claims = b64urlJson(parts[1]);
    const signature = Buffer.from(parts[2], "base64url");
    if (header.alg !== "EdDSA") return { ok: false, error: "unsupported_alg" };
    if (Object.keys(header).some((k) => !["alg", "kid", "typ"].includes(k))) {
      return { ok: false, error: "unsupported_header" };
    }
    if (header.typ !== "JWS") return { ok: false, error: "unsupported_typ" };
    if (header.kid !== key.kid) return { ok: false, error: "unknown_kid" };
    if (claims.iss !== ISSUER) return { ok: false, error: "unexpected_issuer" };
    const publicKey = crypto.createPublicKey({ key, format: "jwk" });
    const ok = crypto.verify(
      null, Buffer.from(parts[0] + "." + parts[1], "ascii"),
      publicKey, signature);
    return ok ? { ok: true, claims }
              : { ok: false, error: "signature_verification_failed" };
  } catch (err) {
    return { ok: false, error: "malformed_jws" };
  }
}

function digestBody(payload, redactFields) {
  const redact = new Set(redactFields || []);
  const body = {};
  for (const [k, v] of Object.entries(payload)) {
    if (k === "receipt" || redact.has(k) || UNSIGNED.includes(k)) continue;
    body[k] = v;
  }
  if (body.evidence_pack && typeof body.evidence_pack === "object"
      && "receipt" in body.evidence_pack) {
    body.evidence_pack = { ...body.evidence_pack };
    delete body.evidence_pack.receipt;
  }
  return body;
}

function verifyReceiptJws(jws, publicKeyJwk) {
  const result = verifyJws(jws, publicKeyJwk);
  if (!result.ok) {
    return { signature_valid: false, result_matches: null, error: result.error, recovery: RECOVERY };
  }
  return { signature_valid: true, result_matches: null, claims: result.claims };
}

function verifyResultObject(result, publicKeyJwk) {
  if (!result || typeof result !== "object") {
    return { signature_valid: false, result_matches: false, error: "result_must_be_object", recovery: RECOVERY };
  }
  const jws = result.receipt && result.receipt.jws;
  if (typeof jws !== "string" || !jws) {
    return { signature_valid: false, result_matches: false, error: "no_receipt_jws", recovery: RECOVERY };
  }
  const verified = verifyJws(jws, publicKeyJwk);
  if (!verified.ok) {
    return { signature_valid: false, result_matches: false, error: verified.error, recovery: RECOVERY };
  }
  const redacted = (verified.claims.redacted_fields || [])
    .filter((f) => typeof f === "string");
  const digest = crypto.createHash("sha256")
    .update(canonicalize(digestBody(result, redacted)), "utf8")
    .digest("hex");
  return {
    signature_valid: true,
    result_matches: digest === verified.claims.result_sha256,
    result_digest: digest,
    claims: verified.claims,
  };
}

module.exports = {
  ISSUER, PUBLIC_KEY, canonicalize, digestBody,
  verifyJws, verifyReceiptJws, verifyResultObject,
};
