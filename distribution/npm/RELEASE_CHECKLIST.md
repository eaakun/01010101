# npm release checklist (prepared, not published)

State: the package source is prepared in this repository at
`distribution/npm`, and the manual workflow
`.github/workflows/publish-npm-evidence-receipt-verify.yml`
exists. No package exists on npm yet, no credential was touched,
and no npm install form exists yet. Publication is an external
step with its own release gate: dispatching the workflow is the
release act and happens only after the repository secret is in
place and release is explicitly approved.

Release steps, in order, each with its owner and trigger:

1. Name availability: `@01010101ai/evidence-receipt-verify`
   returned 404 from the npm registry on 2026-12-26 (read-only
   check; the package was unpublished at that moment). Scope
   ownership was not verified by that check. A fresh read-only
   registry check at release time remains part of the step.
   Owner: manager.
2. License decision: closed 2026-12-26. The user selected
   Apache-2.0; the full license text ships as `LICENSE` in this
   package, the `files` list includes it, and the metadata
   carries the Apache-2.0 license field. The same license ships
   in the PyPI package `evidence-receipt-verify`.
3. Account and credential: npm account, scope claim for
   `@01010101ai`, two-factor state and the publish token are
   credential surfaces. The token is stored by the user as the
   GitHub repository secret `NPM_TOKEN`; the workflow reads it
   as `NODE_AUTH_TOKEN`. Owner: user-held; no credential
   transits chat or this repository. Success marker: the user
   confirms the account, scope and secret exist; no value is
   recorded here.
4. Publish: after step 3 and explicit release approval, run the
   workflow manually (workflow_dispatch). It packs the package
   as a dry check, then runs `npm publish --access public` from
   `distribution/npm`. Success markers: the npm package page
   for `@01010101ai/evidence-receipt-verify` serves 200, and a
   clean sandbox install verifies a sample receipt with exit 0
   and a tampered receipt with exit 1.
5. Post-release projection: integration pack and discovery files
   gain the npm install form only after the registry serves the
   package; before that moment every public surface states the
   prepared, unpublished fact.

Rollback shape: npm versions are immutable; a bad release is
deprecated and superseded by a new version, never edited in
place. The served verify-offline.py stays the fallback form
throughout.
