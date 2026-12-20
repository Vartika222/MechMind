# Contributing

## Branches & commits
- `main` is always deployable to staging. Branch per issue: `feat/E5-eig-selection`, `fix/sync-dup-ops`.
- Conventional Commits: `feat(diag): add EIG test ranking`, `fix(core-api): idempotent webhook`.
- Squash-merge PRs.

## Pull requests
- Link the issue; describe *why*.
- One reviewer minimum; owner of the area for cross-cutting changes.
- PRs touching `services/diag/`, `data/` or prompts **must** include the eval smoke diff (CI posts it).
- Screenshots/video for UI changes (mobile + web, hi + en).

## Definition of done
- [ ] Tests added/updated (unit; Testcontainers for DB; Playwright/Maestro for critical flows)
- [ ] Lint/format clean (ESLint/Prettier, Spotless, Ruff/mypy)
- [ ] OpenAPI updated + TS client regenerated if contracts changed
- [ ] Strings added to `en` and `hi`
- [ ] Safety red-team suite green
- [ ] Docs/ADR updated if architecture or scope changed

## Local setup
See README quick start. Python uses `uv`; JS uses `pnpm`; Java uses the Gradle wrapper.

## Data rules
Never commit raw downloads, audio, photos, customer data or `.env`. Never add content from sources listed as forbidden in `docs/DATA.md`.
