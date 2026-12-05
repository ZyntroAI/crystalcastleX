## 📋 Pull Request

### Type of Change
- [ ] 🐛 Bug fix
- [ ] ✨ New feature
- [ ] ♻️ Refactor / performance (no intended behavior change)
- [ ] 📝 Documentation update
- [ ] 🔒 Security improvement
- [ ] ⬆️ Dependency update
- [ ] 💥 Breaking change (API contract, config, or behavior)

### 📝 Summary
**What does this change do?**
<!-- 1-3 sentences: what changed and why. -->

**Key decisions / trade-offs** (optional)
<!-- Anything reviewers should look at first. -->

### 🔗 Related Issue
Closes #

### 🧪 Testing
**How was this tested?**
<!-- Commands run, scenarios covered, edge cases, manual steps. -->

- [ ] Unit tests added or updated
- [ ] Integration tests added or updated (if applicable)
- [ ] Manually verified locally (describe above)

### ✅ Quality Checks
- [ ] `ruff check .` passes locally
- [ ] `ruff format --check .` passes locally
- [ ] `mypy` passes (if type checking is enabled)
- [ ] `pytest` passes locally
- [ ] `pip-audit` shows no HIGH or CRITICAL vulnerabilities
- [ ] Documentation updated where needed (README, docstrings, OpenAPI descriptions)

### 🔐 Security
- [ ] No credentials, API keys, tokens, or secrets are included in this PR
- [ ] New or changed inputs are validated (Pydantic models / path and query constraints)
- [ ] New or changed endpoints enforce the required authentication and authorization
- [ ] Follows the repository security guidelines
- [ ] I have reviewed my own diff for potential issues

### ⚠️ Special Attention
- [ ] Changes workflow files (`.github/workflows/`) → requires DevOps review
- [ ] Changes dependencies (`pyproject.toml`, `requirements*.txt`, lock files) → security review runs automatically
- [ ] Changes environment variables or config templates → `.env.example` and Helm values updated
- [ ] Changes API endpoints or response schemas → OpenAPI schema verified, consumers notified
- [ ] Includes database migrations → reviewed for reversibility and data safety
- [ ] Changes Kubernetes / Helm manifests → deployment reviewed

### 🚀 Deployment Notes (optional)
<!-- Rollout order, feature flags, required env vars, migration steps, rollback plan. -->