รวมและเรียบเรียง .github/pull_request_template.md ใหม่ให้เป็นชุดเดียวที่สะอาด ตัดข้อความซ้ำซ้อนและ tag/fence ที่หลุดในต้นฉบับออก พร้อมรองรับทั้งส่วนเฉพาะของ CrystalCastle และมาตรฐาน monorepo (Python + React/TS + security/observability + rollback)
## Summary
<!-- Briefly describe what this PR changes and why. -->

- **Purpose:**
- **Changes:**
- **Impact:**
- **Key decisions / trade-offs (optional):**
- **Linked Issue / ADR:** Closes #<!-- issue number --> | Relates to #<!-- issue number --> | ADR/RFC:

## Type of Change
- [ ] 🐛 Bug fix (`fix`)
- [ ] ✨ New feature (`feat`)
- [ ] ♻️ Refactor / performance (`refactor` / `perf`)
- [ ] 📝 Documentation update (`docs`)
- [ ] 🔒 Security improvement (`security`)
- [ ] ⬆️ Dependency update (`chore` / `deps`)
- [ ] 💥 Breaking change (API contract, config, or schema — ADR attached/linked)

## How to Test
<!-- Exact local steps or commands for reviewers to verify behavior. -->

```bash
npm run lint && npm run typecheck
npm test

Part 1: CrystalCastle-Specific Checks (Required if touching deploy, API, or AI logic)
 * [ ] Failover tested: Verified Groq outage falls back to Gemini -> OpenAI with valid responses
 * [ ] Cache valid: Enforced 60s TTL and no stale data after POST/PUT/PATCH/DELETE
 * [ ] Logs visible: Severity matrix and request_id appear in Vercel logs
 * [ ] Cost tracking: Token usage per provider is recorded in analytics
 * [ ] Bilingual (EN/TH): User-facing strings have both EN and TH keys
Part 2: General PR Quality & Monorepo Checks (All PRs)
 * Governance & Repo Hygiene:
   * [ ] Description covers Purpose, Changes, Impact, Testing, and issue link; reviewers match .github/CODEOWNERS
   * [ ] New files sit in their proper paths (lib/, docs/, tests/, etc.); no .env, .env.local, package-lock.json, node_modules, or *.tgz
   * [ ] README.md, docs/guide/, CHANGELOG.md, or agent rules (AGENTS.md, CLAUDE.md, .claude/rules/) updated if behavior/invariants changed
 * Testing & Coverage:
   * [ ] Unit tests added/updated (target: 80%+ min, 90% goal; coverage did not drop)
   * [ ] Integration / API / E2E / UI print-layout tests added or verified (if applicable)
   * [ ] Manually verified locally per How to Test
 * Backend (Python):
   * [ ] ruff check . && ruff format --check . passes
   * [ ] pyright passes (no new Any or type suppressions without justification)
   * [ ] pytest passes; pip-audit / Trivy shows no unresolved HIGH/CRITICAL issues
 * Frontend (React / TS):
   * [ ] pnpm run typecheck (tsc --build --noEmit) passes
   * [ ] pnpm run lint passes (no any or @ts-ignore)
   * [ ] Vitest / build passes
 * Security & Observability:
   * [ ] No hard-coded credentials, API keys, tokens, connection strings, or .env* secrets
   * [ ] Inputs validated (Pydantic v2 / Zod / query & path constraints) and AuthN/AuthZ enforced on new/modified routes
   * [ ] Cleanup/admin endpoints gated out of production and audit-logged
   * [ ] Structured JSON logs include request_id, trace_id, span_id (OTel spans updated if needed)
   * [ ] Self-reviewed full PR diff
Special Attention & Deployment
 * [ ] Workflow / CI changes (.github/workflows/) -> DevOps/SRE review (active workflows only; nothing from notuse/)
 * [ ] Dependencies / lockfiles (pyproject.toml, pnpm-lock.yaml) -> supply-chain review
 * [ ] Env vars / config -> .env.example, turbo.json, Helm/K8s/Vercel configs updated; build size less than 50MB with .vercelignore excluding vitest.config.js, task.md, and tiktok*
 * [ ] API contracts / schemas -> OpenAPI updated & consumers notified
 * [ ] Alembic migrations -> verified upgrade() + downgrade() and data-loss risk
 * [ ] Preview deploy has no runtime errors; ready for Squash and Merge once CODEOWNERS approvals are in place
Deployment & Rollback Notes
<!-- Rollout order, feature flags, env vars, migration steps, and exact rollback command/plan. -->

### สิ่งที่ปรับจากต้นฉบับ
* **แก้โครงสร้างที่พัง:** ปิด code fence ของ `How to Test`, แปลงรายการ `* [ ]` ให้เป็น Markdown task list จริง และตัด `<FollowUp>` ที่ติดมาออก
* **รวมเช็กลิสต์ไม่ให้ซ้ำ:** ผสานส่วน Governance/Hygiene ของ CrystalCastle เข้ากับ Backend/Frontend/Security/Observability ของ Monorepo ให้สแกนง่ายขึ้น
* **ปรับข้อความให้ตรงกับ parser/เอกสาร:** เปลี่ยน `→` เป็น `->` และเลี่ยงสัญลักษณ์เปรียบเทียบดิบในส่วนสรุปขนาดไฟล์

<FollowUp label="Want me to create a matching .github/CODEOWNERS file for these paths?" query="Create a .github/CODEOWNERS file matching the CrystalCastle Reviewer Quick Guide path rules."/>

