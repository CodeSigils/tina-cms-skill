# Repository Instructions

Scope: maintainer and authoring conventions for this repository. This file is
not part of the runtime payload and is never loaded by the installed skill.

## Layout And Boundaries

The repository has exactly two boundaries:

- Runtime payload: `skills/tina-cms/` (`SKILL.md`, `references/`,
  `agents/openai.yaml`). This is the single portable skill directory that ships
  to every host. It is the only thing the installed skill loads.
- Authoring-only: `docs/` (`docs/README.md`, `docs/tutorial-first-validation.md`,
  `docs/how-to-update-runtime-reference.md`, `docs/research/`, and
  `docs/official-links.md`), plus `README.md`,
  `SECURITY.md`, `LICENSE`, `AGENTS.md`, `docs/roadmap.md`, `scripts/`,
  `tests/`, and `.github/`. Nothing here is loaded at runtime.

The dependency is one-way: references are distilled **from** `docs/research/`.
The reverse is never allowed.

## Orient Before You Change

Before starting any change, read [`docs/roadmap.md`](docs/roadmap.md) (Milestones,
`Shipped`, and `Backlog`) and [`docs/research/index.md`](docs/research/index.md)
for the project's current state.

After that orientation, use the [authoring documentation map](docs/README.md) to
choose the appropriate tutorial, task guide, reference, or explanation. This
file remains the canonical owner of repository policy and required gates.

- Check the `Backlog` so you do not redo planned or deferred work; a parked item
  (for example, one blocked on a missing provider) is deliberate, not forgotten.
- Confirm against `Shipped` what has already landed, and keep an item's ID when
  moving it forward.
- At phase close, move a landed `Backlog` item to `Shipped` with its landing date
  (see the phase-close gate below).

## Research Before You Write

A new or changed finding, reference, or version claim is grounded in a primary
source before it is written, never reconstructed from memory:

- Cite at least one source with a URL and a checked date. An official TinaCMS
  documentation page, the `tinacms/tinacms` issue tracker, npm, or the packaged
  source is acceptable. Record it as the finding's source and, when it is a
  documentation page, as a `skills/tina-cms/references/source-registry.md` row.
- If a claim cannot be verified against a primary source, record it as TIER4 and
  keep it out of a runtime reference. Say the link or behavior is unverified
  instead of asserting it.
- No version floor, known-bad window, or "current stable" claim is written from
  memory. Read it from the dated
  `skills/tina-cms/references/version-registry.md`, and re-verify against npm
  before changing it.
- `tests/check-skill.mjs` fails a runtime reference whose provenance header
  cites a finding ID that is not registered in `docs/research/index.md`.

## Editing Rules

- Never link `docs/research/` from a runtime file. The runtime payload must not
  contain a loadable path, markdown link, or relative climb into `docs/research/`
  or any path outside `skills/tina-cms/`.
- No reference-only edits. Every substantive change to a file under
  `skills/tina-cms/references/` must be backed by a finding in `docs/research/`.
  Only trivial typo, whitespace, or link corrections are exempt.
- Automated exception to the previous rule: the Section A stable-line rows of
  `skills/tina-cms/references/version-registry.md` may be refreshed by the
  scheduled freshness workflow after live npm verification — the run's
  `docs/research/research-log.md` session entry records the basis, and the run
  gates the edit with `tests/check-skill.mjs` and `scripts/check-versions.mjs`
  before pushing. Security floors, known-bad windows, and blocked-version
  entries are never automated and remain research-backed human edits.
- Every reference carries a provenance header citing its findings (finding ID +
  tier + checked date + recheck trigger).
- Every finding ID (`INST-*`, `CLI-*`, `SCHEMA-*`, `API-*`, `DEPLOY-*`,
  `CLOUD-*`, `SELF-*`, `TDOCS-*`, `STYLE-*`) is registered exactly once in
  `docs/research/index.md`, which also owns the tier definitions. A finding ID
  that appears in a topic file but is not registered (orphan), or is registered
  more than once (duplicate), is a defect.
- Any change to a `docs/research/` topic file updates `docs/research/index.md`
  in the same commit, so the finding and its registration always move together.
- Never lower a version floor, invent a CVE, a vulnerable range, or a "patched"
  version, present a single "current version" as timeless truth, or recommend
  `@latest` as a repair default. Floors and windows live only in the dated
  `skills/tina-cms/references/version-registry.md`.
- Every external link in a runtime reference comes from
  `skills/tina-cms/references/source-registry.md`. Do not invent or paste a
  remembered URL.

Checks b, c, d, g, h, and j in `tests/check-skill.mjs` enforce these rules.

## Commit Message Contract

Every commit has a concise imperative subject and a body with both fields, in
this order:

```text
<imperative subject>

what: Describe the files, behavior, or documentation changed.
why: Explain the user need, evidence, or design reason for the change.
```

`scripts/check_commit_messages.py` enforces a concise subject plus non-empty
`what:` then `why:` fields. The `.githooks/commit-msg` hook runs it on every
commit and the `validate` workflow runs it on pull requests and pushes to
`main`; run it manually per [Verification](#verification).

Do not add AI or agent attribution, `Co-authored-by` trailers, or authorship
claims to commits or files. Provenance belongs to the repository owners.

## No Changelog

This repository keeps no `CHANGELOG.md` and no changelog file under any other
name. The commit history is the canonical change record: every commit body
carries `what:` then `why:`. Research and decision records hold detailed
rationale, and `docs/roadmap.md` tracks durable milestones, phase status, and
maintenance triggers. Do not reintroduce a changelog.

## Roadmap And Capabilities

A change that adds a capability or a runtime reference is a roadmap event, not
only a commit:

A capability moves through a fixed order: research and record findings, open a
roadmap Milestone whose scope names the capability and points at the research
topic file, build the runtime reference(s) and route them from SKILL.md, then
record a `Shipped` row with the landing date and commit range. Detailed concerns,
caveats, and recommendations live in the research topic file and the runtime
reference, not in this roadmap.

- When a capability begins, add a Milestone phase to `docs/roadmap.md` describing
  its scope.
- When it lands, add a `Shipped` row with the landing date and the commit range,
  and mark the phase complete once its documentation gate is done.
- Extend an existing phase instead of inventing a new one when the work belongs
  to it, and keep a `Backlog` item's ID when it moves forward.

## Working Plan Is Not Shipped

The build plan under `.omo/plans/` is a build artifact and is never copied into
the repository. `docs/roadmap.md` is the shipped distillation.

## Enabling The Git Hooks

The hooks under `.githooks/` are not active until the repository opts in:

```bash
git config core.hooksPath .githooks
```

Two hooks run on every commit:

- `.githooks/pre-commit` runs the fast structural check
  `node tests/check-skill.mjs`.
- `.githooks/commit-msg` runs the commit-message policy
  `python3 scripts/check_commit_messages.py --message-file "$1"` against the
  pending message.

Each exits 0 on a clean tree and blocks the commit on findings; a missing
interpreter is skipped with a message rather than blocking. Do not commit with
`--no-verify`.

## Repository Shape And Operations

This file is also the operational reference: the repository has no
`CONTRIBUTING.md` and no `MAINTENANCE.md`. Facts needed before git- or
settings-shaped changes:

- **Shipping line:** `main`, with changes committed directly — there is no
  pull-request flow. The `protect-main` ruleset blocks only branch deletion and
  force-pushes; ordinary pushes are allowed. A stronger require-PR baseline is a
  future deliberate decision, not current state.
- **Concurrent writer:** the scheduled `.github/workflows/freshness.yml` run
  pushes to `main` as `github-actions[bot]` (research-log append, plus
  stable-line refreshes under the automated exception above). Before pushing
  from any checkout: `git fetch` and rebase onto `origin/main`. The append-only
  tail of `docs/research/research-log.md` surfaces races as ordinary rebase
  conflicts — resolve them chronologically, keeping every session entry.
- **Security posture (enabled 2026-10-20):** secret scanning and push
  protection, Dependabot alerts, Dependabot security updates, malware alerts,
  private vulnerability reporting, and CodeQL default setup (alerts only).
- **No Dependabot config, deliberately:** there is no `.github/dependabot.yml`
  because the repository is dependency-free (Node ESM and Python stdlib, no
  lockfile). Do not add one without a dependency first.
- **Merge settings:** auto-merge and delete-branch-on-merge are unused — there
  are no pull requests to merge.

## Verification

Run the deterministic checks before claiming completion:

```bash
node tests/check-skill.mjs
node scripts/check-versions.mjs tests/fixtures/versions/current.json
python3 skills/tina-cms/scripts/check_runtime_contract.py --self-test
python3 skills/tina-cms/scripts/check_runtime_contract.py
python3 scripts/check_commit_messages.py HEAD
```

## Runtime Shared Inspect-First Contract

The runtime payload uses a C-036-style shared inspect-first routing contract,
adapted to TinaCMS. This is a structural guard only, not behavioral proof.

- Canonical owner: `skills/tina-cms/SKILL.md## Shared inspect-first method`
  (`#shared-inspect-first-method`). It defines the inspect-before-advising
  sequence and the stable boundary invariants.
- Routed domain references carry exactly one routed delta link near the top:
  `../SKILL.md#shared-inspect-first-method` (relative
  from `skills/tina-cms/references/*.md` to `skills/tina-cms/SKILL.md`),
  plus an explicit `topic-specific delta` marker. They must not redefine the
  canonical `## Shared inspect-first method` heading.
- Routed domain references: `project-inspection.md`, `conventions.md`,
  `cli.md`, `schema-and-content.md`, `content-api-and-deployment.md`,
  `ui-and-customization.md`, `tinadocs-openapi-and-styling.md`.
- Excluded point-of-use registries: `source-registry.md` and
  `version-registry.md` remain registries and must not carry the routed delta
  link.
- Boundary invariants encoded by the guard include: inspect before advising;
  no `docs/research/` in runtime; external links only from
  `references/source-registry.md` (missing link => unverified/omit);
  version-sensitive advice checked against `references/version-registry.md`,
  never `@latest` as a repair default; host != backend; TinaDocs only when
  present; never hand-edit generated output; preserve lockfile/content/secrets;
  diagnostic vs change; diff/backup for mutating or generated actions.
- Anchor stability is part of the contract: `#shared-inspect-first-method` and
  the canonical heading are stable contract surfaces. Renaming either requires
  updating the guard, routed refs, manual evals, and authoring links in the
  same change.
- `skills/tina-cms/scripts/check_runtime_contract.py --self-test` and
  `python3 skills/tina-cms/scripts/check_runtime_contract.py` are required
  deterministic checks and run in CI. Manual behavioral coverage lives in
  `docs/evals/shared-inspect-first-routing.md`.

### Canonical Link Shapes

Use link shapes that match the boundary being crossed. Do not invent new shapes
without updating the checks that enforce them.

| Context | Canonical shape | Notes |
| :--- | :--- | :--- |
| Routed runtime ref -> canonical SKILL method | `../SKILL.md#shared-inspect-first-method` | Relative inside `skills/tina-cms/`; required by contract guard. Write as a Markdown link only inside runtime refs. |
| Runtime ref -> another runtime ref | Relative path within `skills/tina-cms/` | No `docs/research/`, no repo-external absolute paths, no climbs outside skill root. |
| Runtime ref -> external docs | URL only in `references/source-registry.md`; other runtime refs cite registry | Missing registry link => unverified/omit. |
| Authoring doc -> runtime/authoring file | Repo-relative path that resolves from the linking file | Validated for maintained navigation docs by `tests/check-skill.mjs`. |
| AGENTS/README/doc cross-reference | Repo-relative from the current file; prefer stable anchors only for owned headings | Fragment links are allowed when the target heading is stable and checked. |

The behavioral scenario suite (`node tests/run-scenarios.mjs`) is LLM-judged and
degrades to exit 2 when no model provider is configured; exit 2 means
"could not run", not "findings". It is read-only by default; after an
intentional first green run, pass `--write-baseline` to record R-1's baseline.
`quick_validate.py` from the Codex skill-creator is an optional manual check,
not a required repository step.

## Documentation Drift Review

Some changes make other root documents stale without touching them. When a
change alters any of the following, review and update the affected root
authoring documents in the same commit, and record what was reviewed in the
commit body:

- the runtime-payload scope or layout (`skills/tina-cms/`: what the skill covers
  or refuses to do);
- CI, workflows, hooks, or the verification machinery (`tests/`, `scripts/`,
  `.github/`, `.githooks/`);
- the roadmap (`docs/roadmap.md`).

The authoring documents in scope are:

| Document      | Review when                                     | Confirm                                                                                            |
| :------------ | :---------------------------------------------- | :------------------------------------------------------------------------------------------------- |
| `README.md`   | scope, install, or verification changes         | Overview, Install, Verification, and See Also still match reality                                  |
| `SECURITY.md` | scope, trust surface, or release-policy changes | `Scope`, `Secret Handling`, and `Supported Versions` still match, and `Last reviewed` is refreshed |
| `AGENTS.md`   | layout, rules, machinery, or repository-settings changes  | Boundaries, Editing Rules, Repository Shape And Operations, and Verification still match reality |
| `docs/README.md` | authoring-documentation navigation or classification changes | Links remain valid and each document has one clear role |
| `docs/tutorial-first-validation.md` | first-pass validation commands or expected outcomes change | The learning sequence and its expected exits remain accurate |
| `docs/how-to-update-runtime-reference.md` | reference-authoring procedure or policy changes | The task steps defer policy and gates to this file rather than duplicating them |
| `docs/evals/shared-inspect-first-routing.md` | shared inspect-first contract, routed refs, or manual eval coverage changes | Eval scope, setup, pass/fail criteria, and linked contract surfaces remain accurate |

`tests/check-skill.mjs` verifies these documents exist, that `SECURITY.md`
carries a `Last reviewed` date, that this section names the required set, and
that the authoring-navigation documents resolve their local links and headings.
It cannot judge semantic staleness, so the review itself is a human or agent
step.

## Mandatory Phase-Close Documentation Gate

At the end of every roadmap phase, before reporting the phase complete or
starting the next one:

1. Update every affected authoring document: the relevant `docs/research/` topic
   file and its provenance header, `docs/research/index.md` (registrations), the
   `docs/research/research-log.md` session entry, `docs/roadmap.md` (phase status,
   acceptance evidence, the `Shipped` table, and moving any landed backlog item
   from `Backlog` to `Shipped` with its landing date), the root documents named by
   [Documentation Drift Review](#documentation-drift-review) (`README.md`,
   `SECURITY.md`, `AGENTS.md`), and any runtime reference distilled from a changed
   finding.
2. Update checked dates where evidence was rechecked and verify affected
   relative Markdown links.
3. Record any intentionally unchanged document with the reason in the handoff.

A phase is not complete until its documentation updates and verification are
complete.
