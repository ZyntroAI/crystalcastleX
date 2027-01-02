เรียบเรียงและปรับปรุง Crystal Castle — Reviewer Checklist ให้สอดคล้องกับบริบทปัจจุบันของ repo (รวมทั้งจุดที่ต้องระวังเรื่อง legacy/deprecation เช่น Line Notify ที่สิ้นสุดบริการไปแล้ว, ชื่อ repo/workflow ที่เปลี่ยนจากชุดก่อนหน้า และความสอดคล้องของ test/deploy stack)
# ✦ Crystal Castle — Reviewer Checklist

> ใช้ checklist นี้ทุกครั้งก่อน merge PR เข้า `main` (EN/TH)

---

## 🔐 Security
- [ ] ไม่มี hardcoded secrets, API keys, tokens หรือ connection strings ในโค้ด
- [ ] ทุก credential ผ่าน GitHub Secrets / Vercel Env เท่านั้น (ไม่ commit `.env` หรือ `.env.local`)
- [ ] แยก scope ชัดเจน: `NEXT_PUBLIC_*` เฉพาะ client; service role / secret keys ใช้เฉพาะ server-side
- [ ] ไม่มีไฟล์ต้องห้ามหรือ artifact หลุดเข้า repo (`node_modules`, `package-lock.json`, `*.tgz`)

---

## 🐍 Python & TypeScript Code Quality
- [ ] **Python:** ผ่าน `ruff check . && ruff format --check .` และ `pyright`, มี `try/except` ครอบ HTTP calls, ใช้ `logging` แทน `print()`, มี docstring, ไม่มี mutable default arguments
- [ ] **Frontend / TS:** ผ่าน lint + typecheck, ชื่อตัวแปรชัดเจน, ไม่มี magic numbers หรือ `@ts-ignore` โดยไม่มีเหตุผล

---

## 🧪 Testing
- [ ] Unit/integration tests ผ่านทั้งหมด (**0 failing**), coverage ไม่ลด (เป้าหมาย ≥ 80–90% ตามสโคป)
- [ ] External API / Supabase calls ถูก mock ใน test environment
- [ ] มี test env vars/secrets พร้อมและรัน `How to Test` บนเครื่องผ่าน

---

## 🔗 Affiliate Links & Data Integrity
- [ ] `upsert_link()` และ `update_status()` สอดคล้องกับ schema ของ `affiliate_links` และ `link_monitor_log`
- [ ] Response ที่ไม่ใช่ `200` ถูกจัดการเป็น `"down"` และบังคับ cache TTL / invalidation หลัง mutation ตามสเปก
- [ ] ไม่มี affiliate URL ถูก hardcode ในโค้ดหรือ caption (ใช้แหล่งข้อมูลที่กำหนดและ link-in-bio ตามนโยบาย)

---

## ⚙️ GitHub Actions & CI/CD
- [ ] ใช้เฉพาะ **Active workflows** (ห้ามรันไฟล์ใน `.github/workflows/notuse/`)
- [ ] Jobs ที่เกี่ยวข้องผ่านทั้งหมด (เช่น `ci.yml`, `security-scan.yml`, `ai-validation.yml`, `monitor.yml`) และไม่พิมพ์ secret ลง logs
- [ ] หากแตะ workflow/path ใน `.github/CODEOWNERS` ได้รับการอนุมัติจากเจ้าของ path ครบ

---

## 📄 Documentation
- [ ] อัปเดต `README.md`, `CONTRIBUTING.md` หรือ `docs/guide/` เมื่อเปลี่ยนพฤติกรรมหรือ workflow
- [ ] เพิ่มบันทึกใน `docs/logs/index.md` สำหรับการเปลี่ยนแปลงสำคัญ
- [ ] Mermaid diagram (ถ้ามี) render ได้ถูกต้องและตรงกับสถาปัตยกรรมจริง

---

## 🎨 Content & Platform
- [ ] Caption ตรง brand voice: **Trendy · Minimalist · Authoritative** (รองรับ EN/TH ตามที่กำหนด)
- [ ] ระบุ aspect ratio ถูกต้อง (`9:16` / `1:1` / `16:9`) และจำกัด hashtag ไม่เกิน 3 ตัวต่อโพสต์

---

## 🌐 Infrastructure & Domain
- [ ] DNS records ของ `zyntro-media.art` และ Vercel production/preview deploy ผ่านโดยไม่มี runtime error
- [ ] ขนาด build และ `.vercelignore` ถูกต้อง (กันไฟล์ที่ไม่ต้องการออก)
- [ ] **Alerting / Quotas:** ตรวจว่าไม่ได้พึ่งพาบริการที่เลิกใช้งานแล้ว (เช่น Line Notify — ควรย้ายไป webhook/ช่องทางอื่นที่ยัง active) และตรวจโควตา Supabase / AI providers

---

## 🏗️ Architecture Diagram

```mermaid
flowchart TD
    A[Product Image] --> B[AI Pipeline]
    B --> C[Caption Gen\nGroq / Gateway]
    B --> D[Video Gen\nProvider / Mock]
    C --> E[(Supabase Store)]
    D --> E
    E --> F[GitHub Actions]
    F --> G[ShopeeVideo]
    F --> H[Webhook / Alert Channel]
    F --> I[X / Threads]
    E --> J[Link Monitor]
    J -->|status = down| H

✅ Final Sign-off
| Check | Status |
|---|---|
| Security review | [ ] |
| Tests passing | [ ] |
| Docs & diagram verified | [ ] |
| CODEOWNERS approved | [ ] |
| Ready for Squash & Merge | [ ] |
Reviewed by: _______________
Date: _______________
Crystal Castle · Maintained by ZyntroAI / 1napz · Knowledge Log

### จุดที่ปรับจากต้นฉบับ
* **แก้ความขัดแย้งกับเอกสารก่อนหน้า:** รวมเกณฑ์ Python/TS, การแยก `NEXT_PUBLIC_*`, active workflows และ Squash & Merge ให้สอดคล้องกับ `pull_request_template.md` และ `REVIEWER_GUIDE.md`
* **อัปเดตจุดเสี่ยงเชิงปฏิบัติ:** เปลี่ยนจากพึ่งพา Line Notify เป็น webhook/alert channel ที่ใช้งานได้จริง และปรับคำว่า `Meta AI` ในไดอะแกรมให้ยืดหยุ่นตาม provider/mock mode ของโปรเจกต์
* **จัดรูปแบบ Markdown ให้พร้อมใช้:** ใช้ `[ ]` และตารางมาตรฐานเพื่อไม่ให้เกิดปัญหาเวลา copy ไปวางใน PR comment

