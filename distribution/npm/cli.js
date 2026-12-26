#!/usr/bin/env node
"use strict";
const fs = require("node:fs");
const { verifyReceiptJws, verifyResultObject } = require("./index.js");

const args = process.argv.slice(2);
let result;
if (args.length === 2 && args[0] === "--jws") {
  result = verifyReceiptJws(args[1]);
} else if (args.length === 1 && !args[0].startsWith("-")) {
  let parsed;
  try {
    parsed = JSON.parse(fs.readFileSync(args[0], "utf8"));
  } catch (err) {
    console.log("error: cannot read result JSON: " + err.message);
    process.exit(2);
  }
  result = verifyResultObject(parsed);
} else {
  console.log("usage: evidence-receipt-verify result.json");
  console.log("       evidence-receipt-verify --jws <receipt.jws>");
  process.exit(2);
}
console.log("signature_valid: " + result.signature_valid);
console.log("result_matches: " + (result.result_matches === null
  ? "not_checked" : result.result_matches));
if (result.error) console.log("error: " + result.error);
process.exit(result.signature_valid
  && result.result_matches !== false ? 0 : 1);
