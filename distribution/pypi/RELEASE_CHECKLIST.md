# PyPI release checklist (staged, not published)

State: the distribution is prepared and staged in this tree. No
package exists on PyPI, no account or token was touched, and no
pip install form exists yet. Publication is an external step with
its own release gate.

Release steps, in order, each with its owner and trigger:

1. Name availability: the candidate name `evidence-receipt-verify`
   returned 404 from the PyPI index on 2026-12-26 (chain106
   read-only check; the name was unoccupied at that moment and no
   reservation exists). A fresh read-only index check at release
   time remains part of the step. Owner: manager.
2. License decision: closed 2026-12-26. The user selected
   Apache-2.0; the full license text ships as `LICENSE` in this
   package and the metadata carries the Apache-2.0 license field
   and classifier (chain107). The same license ships in the npm
   package `@01010101ai/evidence-receipt-verify`.
3. Account and credential: PyPI account, two-factor state and upload credential (trusted publishing or scoped token) are credential surfaces. Owner: user-held; no credential transits chat or this tree. Success marker: the user confirms the account and upload credential exist; no value is recorded here.
4. Test index first: upload to TestPyPI, install into a clean sandbox, verify a sample receipt and a tampered receipt (exit 0 and exit 1), then the real index under the same version only after the sandbox pass. Success markers: the TestPyPI project page serves 200 and the sandbox check passes; then the PyPI project page for `evidence-receipt-verify` serves 200.
5. Post-release projection: integration pack and discovery files gain the pip install form only after the index serves the package; before that moment every public surface states the staged fact.
6. IETF draft candidate: registration waits for the trigger in the queue item, a stable specification with external citation. No draft exists and none is claimed.

Rollback shape: PyPI releases are immutable per version; a bad
release is yanked and superseded by a new version, never edited
in place. The served verify-offline.py stays the fallback form
throughout.
