# 📇 CrystalCastle – Reviewer Quick Guide

> Single source of truth for reviewing PRs in `ZyntroAI/crystalcastle` *(formerly `Zyntro-Media-AI/crystalcastle`)*

## 🚀 Deploy Essentials
- **Entry:** `index.html` — AI Video Studio
- **Config:** `vercel.json` uses AI Gateway failover: `Groq → Gemini → OpenAI`
- **Ignore:** `.vercelignore` excludes `vitest.config.js`, `task.md`, `tiktok*`
- **Deploy Command:** `vercel deploy --prod --archive=tgz`

## 🔧 Governance & Workflow
- **Active Workflows:** `ci.yml`, `reviewer-checklist.yml`, `auto-apply.yml`, `security-scan.yml`, `ai-validation.yml`
- **Archived:** `release.yml`, `stale.yml`, `dispatchflow.yml` → `.github/workflows/notuse/`

**Auto-Assign Rules (`.github/CODEOWNERS`)**
| Path | Code Owners |
| --- | --- |
| `lib/`, `.github/` | `@coderabbitai`, `@1napz` |
| `docs/` | `@coderabbitai`, `@team-docs` |
| `tests/` | `@coderabbitai`, `@qa-team` |
| `config/` | `@coderabbitai`, `@devops-team` |
| `security/` | `@coderabbitai`, `@team-security` |
| `*` | `@coderabbitai` |

## ⚠️ Common Issues & Quick Fixes
| Symptom | Fix |
| --- | --- |
| Build Timeout | รัน `npm run build` ในเครื่องก่อนเพื่อเช็ก bottleneck |
| File Size Error | บีบอัด asset หรือย้ายไปโฮสต์ภายนอก |
| Rate Limit | ลดความถี่ deploy หรือตรวจโควตา/แผนของ Vercel |
| CI/CD Fail | ตรวจ log ใน `Actions` และลบ job ที่ไม่ได้ใช้ใน workflow |

---

## ✅ Reviewer Checklist (Copy to PR Comment)

### Part 1: CrystalCastle-Specific Checks *(เฉพาะ PR ที่แตะ deploy, API หรือ AI logic)*
- [ ] **Failover tested:** จำลอง Groq ล่มแล้วยืนยันว่า fallback ไป Gemini → OpenAI ได้ถูกต้อง
- [ ] **Cache valid:** บังคับ TTL 60s และไม่มี stale data หลัง `POST`/`PUT`/`PATCH`/`DELETE`
- [ ] **Logs visible:** มี severity matrix และ `request_id` ใน Vercel logs
- [ ] **Cost tracking:** บันทึก token usage แยกตาม provider ลง analytics
- [ ] **Bilingual (EN/TH):** ข้อความที่แสดงต่อผู้ใช้ครบทั้งสองภาษา

### Part 2: General PR Quality *(ทุก PR)*
- **Governance:** Description ครบ (`Purpose`, `Changes`, `Impact`, `Testing`), มี `Closes #id` / `Relates to #id`, reviewer ตรง `CODEOWNERS`
- **Repo Hygiene:** ตำแหน่งไฟล์ตรงหน้าที่, ไม่มี `.env`, `.env.local`, `package-lock.json`, `node_modules`, `*.tgz`, อัปเดต `README.md` หรือ `docs/guide/` เมื่อเปลี่ยนพฤติกรรม
- **Code Quality:** อ่านง่าย ไม่มี magic numbers, ไม่มี secret/token/connection string แบบ hard-code, `npm run lint && npm run typecheck` ผ่าน
- **Testing:** มี `*.test.ts` หรือ `*.spec.ts` สำหรับโค้ดใหม่, coverage ไม่ลด, รัน `How to Test` บนเครื่องผ่าน
- **CI/CD & Artifact:** `ci.yml`, `security-scan.yml`, `ai-validation.yml` เขียว, Preview deploy ผ่านไร้ runtime error, ขนาด build น้อยกว่า 50MB และ `.vercelignore` กรองครบ

---

## 🚦 Merge Gate (4 ข้อก่อน Squash & Merge)
1. **Checks ผ่าน:** Workflow ใน Active list เขียวทั้งหมด (ห้ามรันของที่อยู่ใน `notuse/`)
2. **Scope ครบ:** ผ่าน Part 2 ทุกข้อ และผ่าน Part 1 หากแตะระบบหลัก
3. **Approval ครบ:** อย่างน้อย 1 approve จาก reviewer ที่ถูก assign และครบตามเจ้าของ path ใน `CODEOWNERS`
4. **Deploy ปลอดภัย:** ยืนยันว่าไฟล์ต้องห้ามไม่หลุดและใช้ `vercel deploy --prod --archive=tgz`

> **Placement:** เก็บที่ `.github/REVIEWER_GUIDE.md`, อ้างอิงจาก `CONTRIBUTING.md`, และสรุปส่วน Deploy Essentials ไว้ใต้ H1 ของ `README.md`
