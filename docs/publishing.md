# Publishing snapshots after collection

## Authorization and gate policy

After reviewing PR #2, the user approved its merge, initial release and automatic
data-only publishing (`ENABLE_PAGES=true` and `ENABLE_COLLECTION_PUBLISH=true`).
On **December 30, 2026**, the user established **standing release authorization**
for `main` `deploy.yml` dispatches: once changes are merged to `main` (and after
strict `collect.yml` verification where collector/policy changes are involved),
dispatching `deploy.yml` on `main` no longer requires separate per-release manual
authorization. Self-healing stays `ENABLE_SELF_HEALING=false`; no paid service,
deposit, worker or inference is used.

All technical gates remain unchanged: `deploy.yml` `workflow_dispatch` stays
main-only, pinned to the dispatch SHA, and runs full `npm run check` and
`npm run test:e2e` before deploying. Automatic post-collection publication remains
narrower: **data-only updates to an already published code version**. A push alone
does not publish, and a later collection cannot silently release previously
unpublished code until a `deploy.yml` dispatch on `main` establishes the new
published baseline.

## Pipeline and exact-tree checks

1. `collect.yml` runs its offline parser/documentation preflight and strict collection.
   Together's intentional document-only inventory mode counts as collection, not a
   provider failure. Actual partial failures still retain valid updates and health,
   then fail at **Surface collector failures**. Failed/cancelled collection never
   enters automatic publishing.
2. The collector commits valid `data/` updates and records the **actual pushed SHA
   after any rebase**. Its successful job can call reusable `deploy.yml` only from
   `main`, with both publication gates enabled. No secrets are inherited.
3. The resolver checks out trusted caller/dispatch code, with no persisted checkout
   credentials. It verifies a literal 40-character SHA, current `main` tip, and the
   latest successful `github-pages` deployment baseline. Automatic publication is
   skipped if the baseline is unknown, main advanced, history would roll back, or
   any changed path is outside `data/`. Non-data changes require a `main`
   `deploy.yml` dispatch.
   API work is bounded and metadata/API failures fail closed.
4. The build checks out that exact resolved SHA, installs pinned-lockfile npm and
   Python requirements, runs `npm run check` (including production build), then
   browser/accessibility checks against that exact production artifact and its
   actual Pages base path. One check invocation generates fully verified public
   projections once, then reuses them for the build only after matching source
   inputs and revalidating serialized assets. Scratch files and the private build
   receipt stay outside the Pages artifact; no cross-run projection cache is used.
   The build job retains its 75-minute ceiling. Each verifier retains its 15-minute
   bound; full-corpus test setup retains 20 minutes and preview startup one minute.
   Publishing receives no collector keys. Only the
   static reviewed allowlist, small build metadata and validated native projections
   enter the Pages artifact; never warehouse archives, proofs or raw responses.
5. The deploy job depends on successful resolution and build. It alone gets an
   OIDC token; Pages deployment uses the pinned action and `github-pages` environment.
   All Pages paths share non-cancelling concurrency. Dispatched releases remain pinned
   to their dispatch SHA, not whatever main happens to contain later.

The automatic build may execute newly collected **data**, never candidate scripts
from a failed/PR artifact. The trusted resolver's data-only comparison constrains
which code version can be released. GitHub's deployment record can identify the
caller SHA for reusable runs; its code version is still the baseline, while the
public `publication.json` identifies the exact built data snapshot SHA.

## Freshness metadata

Vite generates `publication.json` in development and production:

- `data_collected_at`: the included `status.json` run timestamp;
- `built_at`: when this build was made (development shows session start);
- `commit_sha`: exact built snapshot if supplied by publishing, otherwise null;
- `mode`: development, local build, manual release or automatic data update.

The UI labels **Collected through** separately from **Site built**. Build time is
not a claimed deployment time or proof that every retained quote was refreshed.
Mismatched status/metadata fails dataset loading rather than presenting a mixed
snapshot as complete. Everything loads from the same static origin; there are no
runtime provider/GitHub API calls. Per-offer stale/failed labels remain independent.

## Release sequence after merge

With `ENABLE_PAGES=true`, `ENABLE_COLLECTION_PUBLISH=true`, and the December 30,
2026 standing release authorization in place, release merged `main` changes
without requiring separate per-release manual authorization:

1. Review and merge the PR after CI passes (PR merges remain human-approved).
2. If collector or policy behavior changed, dispatch and verify `collect.yml` on
   `main` (`gh workflow run collect.yml --repo yogenpro/token3 --ref main`).
3. Dispatch `gh workflow run deploy.yml --repo yogenpro/token3 --ref main` and
   verify the successful run, public `publication.json`, data timestamps and
   native assets. Local mocks/dry-runs are not proof that this hosted publishing
   path ran.

To stop automatic data updates, set `ENABLE_COLLECTION_PUBLISH=false`; collection
continues. Do not bypass failed checks or auto-publish partial data to restore
freshness. No automatic rollback to older snapshots is implemented. Future code,
configuration or documentation changes pause automatic data-only publication until
a `main` `deploy.yml` dispatch establishes the new published baseline.
