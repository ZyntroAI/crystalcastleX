# AGENTS.md — ZyntroAI/crystalcastleX

## Scope & Priority
1. Security & secret hygiene (`CLAUDE.md` / `.github/instructions/*`)
2. Correctness, type safety, and Alembic upgrade/downgrade parity
3. Observability (JSON logs with `request_id`, `trace_id`, `span_id`; OTel spans; `/health`, `/ready`)
4. Tests & coverage gates (80% minimum, 90% target)
5. Docs & rollback notes

## Hard Prohibitions
- Never commit or stage `.env*` (except `*.example`, `*.sample`, `*.template`, `*.dist`).
- Never use `Any` (Python) or `any` / `@ts-ignore` (TypeScript) without an explicit ADR/issue reference.
- Never use `print()`, bare `except:`, raw SQL without justification, or irreversible Alembic migrations.
- Never enable cleanup endpoints in `production`.

## Verification Commands
- Backend: `ruff check . && ruff format --check . && pyright && pytest --cov=app --cov-fail-under=80`
- Frontend: `npm ci && npm run lint && npm run typecheck && npm test -- --run`
- Security: `gitleaks` + Trivy SARIF check
