# npm release checklist (staged, not published)

State: the distribution is prepared and staged in this tree. No
package exists on npm, no account or token was touched, and no
npm install form exists yet. Publication is an external step with
its own release gate.

Release steps, in order, each with its owner and trigger:

1. Name availability: the candidate name
   `@01010101ai/evidence-receipt-verify` returned 404 from the npm
   registry on 2026-12-26 (chain106 read-only check; the package
   was unpublished at that moment). Scope ownership was not
   verified by that check. A fresh read-only registry check at
   release time remains part of the step. Owner: manager.
2. License decision: closed 2026-12-26. The user selected
   Apache-2.0; the full license text ships as `LICENSE` in this
   package, the `files` list includes it, and the metadata
   carries the Apache-2.0 license field (chain107). The same
   license ships in the PyPI package `evidence-receipt-verify`.
3. Account and credential: npm account, scope claim for
   `@01010101`, two-factor state and publish credential are
   credential surfaces. Owner: user-held; no credential transits
   chat or this tree. Success marker: the user confirms the
   account, scope and credential exist; no value is recorded
   here.
4. Dry run first: `npm publish --dry-run` against the staged
   tarball, install the tarball into a clean sandbox, verify a
   sample receipt and a tampered receipt (exit 0 and exit 1),
   then publish under the same version only after the sandbox
   pass. Success marker: the npm package page for
   `@01010101ai/evidence-receipt-verify` serves 200.
5. Post-release projection: integration pack and discovery files
   gain the npm install form only after the registry serves the
   package; before that moment every public surface states the
   staged fact.

Rollback shape: npm versions are immutable; a bad release is
deprecated and superseded by a new version, never edited in
place. The served verify-offline.py stays the fallback form
throughout.
