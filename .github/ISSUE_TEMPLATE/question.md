เทมเพลต Question ต้นฉบับอ่านง่ายแต่ยังขาดจุดคัดแยกที่เข้าชุดกับ bug_report และ feature-request.md ของ CrystalCastleX / SnapzReview โดยเฉพาะการระบุหมวดของ repo (Frontend, FastAPI, CI/CD, Supabase, Knowledge-base) และบริบท environment เพื่อลดการถามกลับ
จุดที่ยกระดับเพิ่ม
 * ชื่อไฟล์ & Frontmatter: เปลี่ยนจาก Question.md เป็น question.md (ตัวพิมพ์เล็ก ไม่มีช่องว่าง) และจัด labels / assignees ให้เป็น YAML array มาตรฐาน
 * Area & Context: เพิ่ม Area และ Context / Runtime เพื่อให้ตอบได้ตรงจุดตั้งแต่รอบแรก (เช่น แยกคำถามระหว่าง Docker, GitHub Actions, Supabase RLS, หรือ product.js)
 * Self-Check ที่ตรงกับ repo: อ้างอิง Knowledge-base/ และ .env.example แทนข้อความทั่วไป
 * Expected Answer Format: เพิ่มช่องสั้น ๆ ว่าต้องการคำตอบแบบไหน (เช่น คำสั่ง, ตัวอย่างโค้ด, หรือแนวทางสถาปัตยกรรม)
เวอร์ชันที่พัฒนาแล้ว (.github/ISSUE_TEMPLATE/question.md)
---
name: ❓ Question
about: ถามคำถาม ขอคำอธิบาย หรือขอแนวทางสำหรับ CrystalCastleX / SnapzReview
title: "[Q] "
labels:
  - question
  - triage
assignees: []
---

# ❓ คำถาม

## 🏷️ Scope & Context
- **Area:** [ ] `Frontend` / `product.js`  [ ] Backend (FastAPI)  [ ] CI/CD (GitHub Actions)  [ ] Supabase / DB  [ ] Docker / Infra  [ ] Knowledge-base / Docs
- **Runtime / Env:** [เช่น Windows 11, macOS, Termux, Python 3.12, Node 22]

## 💬 คำถามของคุณ
> เขียนคำถามให้ชัดเจน ระบุเป้าหมายที่ต้องการและเงื่อนไขที่มีอยู่

## 📋 สิ่งที่ตรวจสอบไปแล้ว
- [ ] อ่าน `README.md` และเอกสารที่เกี่ยวข้องใน `Knowledge-base/` แล้ว
- [ ] ค้นหาใน Issues / PRs ที่มีอยู่แล้ว
- [ ] ตรวจสอบ `.env.example` / config ที่เกี่ยวข้องแล้ว
- [ ] อื่น ๆ:

## 🎯 รูปแบบคำตอบที่ต้องการ
- [ ] คำสั่งหรือ config ตัวอย่าง
- [ ] คำอธิบายเหตุผล / trade-off
- [ ] ลิงก์ไปยังเอกสารหรือโค้ดใน repo

## 🔗 ข้อมูลที่เกี่ยวข้อง
- **PR / Issue / Commit:**
- **Log หรือโค้ดย่อ (ตัด secret ออกแล้ว):**

---
<!-- 💡 ทีมจะช่วยตอบและอัปเดตเอกสารที่เกี่ยวข้องหากเป็นคำถามที่พบบ่อยครับ -->

ตัวอย่างการกรอกจริง
# ❓ คำถาม

## 🏷️ Scope & Context
- **Area:** [x] Docker / Infra  [x] CI/CD (GitHub Actions)
- **Runtime / Env:** macOS, Git, Docker Buildx

## 💬 คำถามของคุณ
> ควรคุมไฟล์ `*.log` และโฟลเดอร์ log ของ worker ไม่ให้หลุดเข้า Git และ Docker build context อย่างไรให้สอดคล้องกับ `.dockerignore` ที่มีอยู่?

## 📋 สิ่งที่ตรวจสอบไปแล้ว
- [x] อ่าน `README.md` และเอกสารที่เกี่ยวข้องใน `Knowledge-base/` แล้ว
- [x] ค้นหาใน Issues / PRs ที่มีอยู่แล้ว
- [ ] ตรวจสอบ `.env.example` / config ที่เกี่ยวข้องแล้ว
- [ ] อื่น ๆ: ตรวจ `devops/troubleshooting-git-errors.md` แล้ว

## 🎯 รูปแบบคำตอบที่ต้องการ
- [x] คำสั่งหรือ config ตัวอย่าง
- [ ] คำอธิบายเหตุผล / trade-off
- [ ] ลิงก์ไปยังเอกสารหรือโค้ดใน repo

## 🔗 ข้อมูลที่เกี่ยวข้อง
- **PR / Issue / Commit:** `#42`
- **Log หรือโค้ดย่อ (ตัด secret ออกแล้ว):** ใช้ `/notify_system/*.log` ร่วมกับ Python + Redis

