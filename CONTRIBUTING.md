# 📋 CONTRIBUTING.md — Crystal Castle X

Here's your complete, production-ready **Contributing Guidelines** — aligned with your existing CLAUDE/AI context, DevSecOps workflows, and multi-stack architecture. Ready to copy-paste directly into your repo.

---

```markdown
# 🤝 Contributing to Crystal Castle X

First off, thank you for investing your time in this project! Every contribution helps build better AI infrastructure. 💜

> **Project:** crystalcastleX — Runner AI powered by Zyntro-Media-AI
> **License:** MIT
> **Code of Conduct:** We strive for a respectful, inclusive community. Please be kind and constructive.

---

## 📑 Table of Contents

- [Code of Conduct](#-code-of-conduct)
- [Before You Start](#-before-you-start)
- [How Can I Contribute?](#-how-can-i-contribute)
- [Development Setup](#-development-setup)
- [AI-Assisted Development](#-ai-assisted-development)
- [Pull Request Process](#-pull-request-process)
- [Security & Quality Checks](#-security--quality-checks)
- [Style Guides](#-style-guides)
- [Release Process](#-release-process)

---

## 🧑‍💼 Code of Conduct

This project is a safe space for collaboration. By participating, you agree to:
- Use welcoming and inclusive language
- Respect different viewpoints and experiences
- Accept constructive criticism gracefully
- Focus on what's best for the community
- Show empathy toward others

---

## 🔍 Before You Start

### ✅ Check Existing Work
- **Search Issues & Discussions** — Your feature/bug may already be discussed
- **Check Project Board** — See what's planned or in progress
- **Review Documentation** — Ensure you understand the architecture before diving in

### 📣 Open an Issue First
Before substantial changes (new features, refactoring, architecture shifts):
1. **Create a discussion** or **issue** describing what you want to do
2. Get feedback from maintainers — this avoids wasted effort!
3. Assign yourself if you plan to work on it

---

## 🎯 How Can I Contribute?

| Type | What to Do | Label |
|------|-----------|-------|
| 🐛 **Bug Report** | Open an issue with steps to reproduce | `bug` |
| ✨ **Feature** | Open a proposal → discuss → implement | `enhancement` |
| 📝 **Docs** | Fix typos, improve README, architecture diagrams | `documentation` |
| 🧪 **Tests** | Add unit, integration, or E2E tests | `tests` |
| 🔧 **Refactor** | Clean code without changing behavior | `refactor` |
| 🔒 **Security** | See [Security Policy](#-security--quality-checks) below | `security` |
| 🤖 **AI/Agent** | Improve prompts, MCP tools, or LLM integration | `ai` |

---

## 🛠️ Development Setup

### 1. Fork & Clone
```bash
git clone https://github.com/ZyntroAI/crystalcastleX.git
cd crystalcastleX
git remote add upstream https://github.com/ZyntroAI/crystalcastleX.git
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env
# Edit with your local values — NEVER commit .env
```

### 3. Install Dependencies
```bash
# Frontend / Node.js
npm install

# Go backend (cron service)
go mod tidy

# Python scripts
pip install -r requirements.txt
```

### 4. Supabase (Optional — for full features)
- Create a Supabase project
- Run SQL migrations from `supabase/migrations/`
- Update `.env` with your project credentials

---

## 🤖 AI-Assisted Development

This project **embraces AI tools** to accelerate development — here's how we do it responsibly:

### ✅ Allowed AI Usage
- **📚 Documentation & Context First** — Read `.claude/` directory, architecture docs, and existing code before asking AI
- **🔗 Reference, Don't Copy Blindly** — Use AI for ideas, explanations, and boilerplate; always review and test the output
- **🧠 Prompt Engineering** — Improve prompts in `.claude/` or `agent-hub/` as a contribution itself
- **📖 Context Files** — Keep CLAUDE.md and skill definitions accurate; they're the "project memory"

### ⚠️ Guidelines
- **Do NOT commit API keys, secrets, or credentials** — `.env` is always in `.gitignore`
- **Review every AI-generated line** — You are responsible for what you commit
- **CodeQL still applies** — AI-assisted code goes through the same security checks
- **Attribute inspiration** — It's good practice to note when AI helped (e.g., "optimized regex with GPT-4o")

### 💡 Working with Project Context
```
.claude/             # Claude skill definitions & project context
knowledge-base/      # MCP servers, AI tools catalog, reference docs
docs/architecture.md # System map — understand before you build
```
These files are the "brain" of the project. Keep them updated as the code changes.

---

## 📌 Pull Request Process

### 1. Create Your Branch
```bash
git checkout main
git pull upstream main
git checkout -b feature/your-description
# Example: feature/add-logs-pagination or fix/cron-timezone
```

### 2. Make Your Changes
- Keep changes **focused** — one feature/fix per PR
- Write clear, concise commit messages
- Update documentation if behavior changes

### 3. Run Checks Locally
```bash
# Lint & format
npm run lint
npm run format

# TypeScript check
npx tsc --noEmit

# Go tests
go test -v -race ./...

# Python lint
flake8 .
```

### 4. Push & Open PR
```bash
git push -u origin feature/your-description
```

Then open your PR with:
- **Clear title** — e.g., "Add pagination to /logs endpoint (50 items/page)"
- **What & Why** — Summary of changes and motivation
- **Screenshots** — if UI changes
- **Tests** — steps to verify your work

### 5. Automated Workflows
Your PR will automatically trigger:
- ✅ CodeQL Analysis — security scanning
- ✅ Dependency review — known vulnerabilities
- ✅ Build & Test — CI validation
- ⏳ Maintainer review — human review before merge

**All checks must pass before merging.**

---

## 🔒 Security & Quality Checks

| Check | When | How to Handle |
|-------|------|---------------|
| **CodeQL** | Every PR & weekly | Review alerts; fix or document as accepted risk |
| **Dependency Review** | Every PR | Run `npm audit fix` or update vulnerable packages |
| **Secrets Scan** | Push/PR | NEVER commit secrets — rotate immediately if leaked |
| **Pre-commit Hooks** | Before commit | Install with `pre-commit install` |

> 🚨 **Security Vulnerabilities:** If you find a security issue, **do NOT open a public issue.** Report privately via GitHub Security Advisories or direct message to maintainers.

---

## 🎨 Style Guides

### General Principles
- **Readability > Brevity** — write for the next contributor, not just your computer
- **Consistency > Perfection** — match the existing style around you
- **Small, Focused Commits** — easier to review and revert if needed

### 🟦 TypeScript / JavaScript
```bash
# We use ESLint + Prettier
npm run lint    # Check issues
npm run format  # Auto-fix formatting
```
- Use `camelCase` for variables/functions
- Use `PascalCase` for components/types
- Prefer `const` over `let`; avoid `var`
- Path aliases (`@/*`, `@/components/*`) are preferred over relative imports

### 🟩 Go
```bash
# Standard Go tooling
gofmt -w .       # Format
go vet ./...     # Catch common issues
go test -race ./...  # Run tests + race detection
```
- Follow [Effective Go](https://go.dev/doc/effective_go)
- Use mutexes properly — protect shared state
- `// Comments` — capitalize, complete sentences
- Test files end in `_test.go`; use table-driven tests where appropriate

### 🐍 Python
- Follow PEP 8
- Use type hints where helpful
- Keep scripts standalone and dependency-light

### 📝 Documentation
- Keep it **alive** — update docs when code changes
- Use Mermaid diagrams for architecture/flows in markdown
- Code examples should be copy-paste runnable
- README = landing page; detailed docs → `docs/` folder

---

## 🚀 Release Process

1. Changes merge into `main` or `develop`
2. Maintainers create version tags: `v1.2.3`
3. Release notes generated from PR labels
4. Docker builds & deployments triggered automatically

---

## 💜 Thank You

Your contributions make this project better for everyone. If you have questions, **don't hesitate to ask.** We're all learning together.

— The ZyntroAI Team
```

---

## 📌 Quick Checklist for Contributors

- [ ] I've read the CLAUDE context and architecture docs
- [ ] I opened/checked an issue before coding
- [ ] My branch follows `feature/description` naming
- [ ] Code passes all lint, type, and test checks locally
- [ ] Documentation updated where relevant
- [ ] No secrets or credentials committed
- [ ] PR has clear description of what & why

---

Would you like me to also prepare:
- **PR Template** (`PULL_REQUEST_TEMPLATE.md`) — auto-loads when you open a PR
- **Issue Templates** — Bug Report, Feature Request, Security Report
- **CODEOWNERS** — Auto-assign reviewers for specific areas

Tap **Fast** and select **Pro** and I'll generate the full contributor workflow kit for you! 😊

# Contributing to CrystalCastle

We welcome contributions to **CrystalCastle**. Please follow the workflow and checks below so PRs can be reviewed and merged smoothly.

## Workflow
1. Fork the repository and keep `main` up to date.
2. Create a branch from `main`:
   ```bash
   git checkout -b feat/your-feature

