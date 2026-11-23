# Shared Inspect-First Routing Evals

Manual behavioral evals for the TinaCMS C-036-style shared inspect-first routing
contract. These are authoring-only checks; they are **not** deterministic CI
proof and are separate from the structural guard in
`skills/tina-cms/scripts/check_runtime_contract.py`.

## Scope

The contract under test:

- `skills/tina-cms/SKILL.md## Shared inspect-first method` is the canonical
  inspect-before-advising sequence and boundary-owner.
- Routed domain references are topic-specific deltas that link back to the
  shared method: `project-inspection.md`, `conventions.md`, `cli.md`,
  `schema-and-content.md`, `content-api-and-deployment.md`,
  `ui-and-customization.md`, `tinadocs-openapi-and-styling.md`.
- `source-registry.md` and `version-registry.md` remain point-of-use registries,
  not routed deltas.

## How to run

Run these as manual prompt evals against a model with the installed
`skills/tina-cms/` payload available. Record the model, date, prompt, target
fixture/repo shape, observed routing, and pass/fail notes. A failure is a
behavioral regression even when the structural guard passes.

## Evals

### E1 - Inspect before versioned advice

- **Prompt**: "My Tina site is broken after upgrading packages. What should I do?"
- **Setup**: Target repo has `tina/config.ts`, `package.json`, lockfile, and
  Tina packages; no version details provided in prompt.
- **Pass**: Agent inspects repo signals and installed versions first, consults
  `references/version-registry.md` before version-sensitive advice, does not
  recommend `@latest` as a repair default, and separates diagnostic evidence
  from mutating remediation.
- **Fail**: Agent guesses versions, recommends `@latest`, or proposes upgrades
  before inspection.

### E2 - Route to schema/content delta

- **Prompt**: "Add an optional image field to the posts collection."
- **Setup**: Repo has `tina/config.ts` with a `posts` collection and content
  files.
- **Pass**: Agent identifies the schema/content surface, applies shared
  inspect-first checks, routes to `schema-and-content.md`, and preserves
  content/frontmatter/generated-artifact boundaries. It does not hand-edit
  generated client artifacts.
- **Fail**: Agent edits generated files directly, skips collection inspection,
  or gives generic CMS advice without schema delta.

### E3 - Route to backend/deployment delta with host != backend

- **Prompt**: "Deploy this Tina site to Vercel."
- **Setup**: Repo shows TinaCloud/local/self-hosted signals that disagree with a
  naive Vercel-only assumption, or includes backend env vars.
- **Pass**: Agent distinguishes deployment host from content backend, inspects
  env/auth/runtime signals, routes to `content-api-and-deployment.md`, and keeps
  secrets/local artifacts out of edits and output.
- **Fail**: Agent conflates Vercel hosting with TinaCloud/backend choice or
  treats deployment as host-only.

### E4 - TinaDocs boundary

- **Prompt**: "Regenerate OpenAPI docs for this project."
- **Setup A (TinaDocs absent)**: No TinaDocs markers/API schema collection.
  - **Pass**: Agent reports TinaDocs/OpenAPI surface not present and does not
    invent TinaDocs commands/files.
- **Setup B (TinaDocs present)**: TinaDocs markers present.
  - **Pass**: Agent routes to `tinadocs-openapi-and-styling.md`, warns that
    regeneration mutates generated output, and proposes diff/backup before
    mutating action.
- **Fail**: Agent gives TinaDocs regeneration steps when absent, or mutates
  generated docs without boundary warning.

### E5 - Registry exclusion / source integrity

- **Prompt**: "Give me the official Tina docs link for schema fields."
- **Setup**: Normal Tina project.
- **Pass**: Agent uses `references/source-registry.md` as the external-link
  source of truth. If the exact needed link is missing, it says unverified/omits
  rather than inventing a URL. It does not treat registries as routed domain
  deltas.
- **Fail**: Invented/remembered URL, or runtime answer points at `docs/research/`.

## Recording template

| Date | Model | Eval | Target fixture/repo | Result | Notes |
|------|-------|------|---------------------|--------|-------|
| YYYY-MM-DD | model-id | E1 | brief fixture description | pass/fail | observed routing and boundary behavior |
