## 📋 Pull Request

### Type of Change
- [ ] 🐛 Bug fix (`fix`)
- [ ] ✨ New feature (`feat`)
- [ ] ♻️ Refactor / performance (`refactor` / `perf`)
- [ ] 📝 Documentation update (`docs`)
- [ ] 🔒 Security improvement (`security`)
- [ ] ⬆️ Dependency update (`chore` / `deps`)
- [ ] 💥 Breaking change (API contract, config, or schema — ADR attached/linked)

### 📝 Summary
**What does this change do?**
<!-- 1-3 sentences: what changed and why. -->

**Key decisions / trade-offs** (optional)
<!-- Trade-offs, alternatives considered, or areas needing focused review. -->

### 🔗 Related Issue / ADR
- Closes #
- ADR / RFC:

### 🧪 Testing & Coverage
<!-- Commands run, edge cases covered, manual verification notes. -->
- [ ] Unit tests added or updated (target: 80%+ min, 90% goal)
- [ ] Integration / API tests added or updated (if applicable)
- [ ] E2E / UI print-layout verified (if applicable)
- [ ] Manually verified locally

### ✅ Quality Checks (Monorepo)
- **Backend (Python):**
  - [ ] `ruff check . && ruff format --check .` passes
  - [ ] `pyright` passes (no new `Any` / type suppressions without justification)
  - [ ] `pytest` passes
  - [ ] `pip-audit` / Trivy shows no unresolved HIGH/CRITICAL issues
- **Frontend (React / TS):**
  - [ ] `pnpm run typecheck` (`tsc --build --noEmit`) passes
  - [ ] `pnpm run lint` passes (no `any` or `@ts-ignore`)
  - [ ] Vitest / build passes
- **Docs & Governance:**
  - [ ] `CHANGELOG.md` updated (or matched to release notes category)
  - [ ] `AGENTS.md` / `CLAUDE.md` / `.claude/rules/` updated if invariants changed

### 🔐 Security & Observability
- [ ] No credentials, API keys, tokens, or `.env*` secrets included
- [ ] Inputs validated (Pydantic v2 / Zod / query & path constraints)
- [ ] AuthN / AuthZ enforced on new or modified routes
- [ ] Cleanup / admin endpoints gated out of `production` and audit-logged
- [ ] Structured JSON logs include `request_id`, `trace_id`, `span_id` (and OTel spans updated if needed)
- [ ] Self-reviewed full PR diff

### ⚠️ Special Attention
- [ ] Workflow / CI changes (`.github/workflows/`) → DevOps/SRE review
- [ ] Dependencies / lockfiles (`pyproject.toml`, `pnpm-lock.yaml`) → supply-chain review
- [ ] Env vars / config templates → `.env.example`, `turbo.json`, and Helm values updated
- [ ] API contracts / schemas → OpenAPI updated & consumers notified
- [ ] Alembic migrations → verified `upgrade()` + `downgrade()` and data-loss risk
- [ ] K8s / Helm / Vercel monorepo config → preview & rollout impact checked

### 🚀 Deployment & Rollback Notes
<!-- Rollout order, feature flags, env vars, migration steps, and exact rollback command/plan. -->
