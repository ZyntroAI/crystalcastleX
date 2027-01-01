---
name: Feature request
about: Suggest an idea for this project
title: ''
labels: ''
assignees: ''

---

**Is your feature request related to a problem? Please describe.**
A clear and concise description of what the problem is. Ex. I'm always frustrated when [...]

**Describe the solution you'd like**
A clear and concise description of what you want to happen.

**Describe alternatives you've considered**
A clear and concise description of any alternative solutions or features you've considered.

**Additional context**
Add any other context or screenshots about the feature request here.

✨ Feature Request Template
 
บันทึกเป็น:
 .github/ISSUE_TEMPLATE/Feature Request.md 
 
 
 
markdown  
---
name: ✨ Feature Request
about: เสนอฟีเจอร์ใหม่หรือปรับปรุงการทำงาน
title: "[FEATURE] "
labels: enhancement
assignees:

---

# ✨ คำขอฟีเจอร์ใหม่

## 📌 ปัญหาที่ต้องการแก้ไข
> อธิบายปัญหาที่คุณกำลังเผชิญอยู่ เช่น "ปัจจุบันฉันต้องทำงานด้วยวิธี... ซึ่งใช้เวลานานและไม่สะดวก"

## 💡 แนวทางที่ต้องการ
> อธิบายสิ่งที่คุณอยากให้มีขึ้น เช่น "ควรมีปุ่มที่กดแล้วทำงานนี้ให้เสร็จในคลิกเดียว"

## 🎯 ประโยชน์ที่จะได้รับ
- [ ] ประโยชน์ที่ 1
- [ ] ประโยชน์ที่ 2
- [ ] ประโยชน์ที่ 3

## 📋 ข้อมูลเพิ่มเติม
> มีตัวอย่าง ภาพหน้าจอ หรือลิงก์ที่เกี่ยวข้องไหม?

---
<!-- 💡 ขอบคุณที่เสนอแนะ! ทีมจะพิจารณาและตอบกลับโดยเร็วครับ 🙏 -->
 
 
 
 
✅ ตัวอย่างกรอกข้อมูลจริง
 
markdown  
# ✨ คำขอฟีเจอร์ใหม่

## 📌 ปัญหาที่ต้องการแก้ไข
> ปัจจุบันข้อความ commit ที่ยาวมากจะแสดงไม่เต็มบนมือถือ ต้องเลื่อนแนวนอน ทำให้อ่านยากและช้าในการตรวจสอบ

## 💡 แนวทางที่ต้องการ
> ควรมีการตัดบรรทัดอัตโนมัติ หรือแสดงแบบย่อพร้อมปุ่มขยาย เพื่อให้อ่านง่ายบนหน้าจอแคบ

## 🎯 ประโยชน์ที่จะได้รับ
- [x] อ่านข้อความได้สะดวกขึ้นบนมือถือ
- [x] ไม่ต้องเลื่อนแนวนอน
- [x] เพิ่มความเร็วในการตรวจสอบประวัติ

## 📋 ข้อมูลเพิ่มเติม
> ดูตัวอย่างภาพประกอบได้ที่: [ลิงก์ภาพ]
 
 
ต้องการสร้างแม่แบบอื่นเพิ่มไหมครับ เช่น Documentation Update, Question, Task, หรือ Discussion 😊


เทมเพลต Feature Request ต้นฉบับอ่านเข้าใจง่ายดี แต่เมื่อนำมาใช้จริงกับ CrystalCastleX / SnapzReview และวางคู่กับ Bug Report ที่เพิ่งยกระดับไป ควรปรับทั้ง ชื่อไฟล์, โครงสร้าง triage, และ ขอบเขตผลกระทบ ให้สอดคล้องกัน
จุดที่ยกระดับเพิ่ม
 * ชื่อไฟล์ & Frontmatter: เปลี่ยนจาก Feature Request.md (มีช่องว่าง เสี่ยงปัญหา path/guard บน Linux/CI) เป็น feature-request.md และจัด YAML frontmatter ให้สอดคล้องกับ bug_report
 * Scope & Priority: เพิ่มหมวด Area (Frontend / product.js, FastAPI, CI/CD, Supabase, Docker, Knowledge-base) และ Priority เพื่อให้ทีมคัดแยกเข้าบอร์ดได้ทันที
 * Acceptance Criteria & Trade-offs: เพิ่มเกณฑ์ตรวจรับ (Acceptance Criteria) และข้อจำกัด/ทางเลือกที่พิจารณาแล้ว (Alternatives Considered) ลดการวนถามซ้ำตอน review
 * Compatibility Guard: เพิ่มเช็กเรื่อง backward compatibility, env/secret impact, และ docs/KB ที่ต้องอัปเดตคู่กัน
เวอร์ชันที่พัฒนาแล้ว (.github/ISSUE_TEMPLATE/feature-request.md)
---
name: ✨ Feature Request
about: เสนอฟีเจอร์ใหม่หรือปรับปรุงการทำงานสำหรับ CrystalCastleX / SnapzReview
title: "[FEATURE] "
labels:
  - enhancement
  - triage
assignees: []
---

# ✨ คำขอฟีเจอร์ใหม่

## 🏷️ Scope & Priority
- **Area:** [ ] `Frontend` / `product.js`  [ ] Backend (FastAPI)  [ ] CI/CD (GitHub Actions)  [ ] Supabase / DB  [ ] Docker / Infra  [ ] Knowledge-base / Docs
- **Priority:** [ ] P1 (High)  [ ] P2 (Medium)  [ ] P3 (Low)
- **Target Surface:** [ ] Desktop  [ ] Mobile / Responsive  [ ] CLI / Automation  [ ] API

## 📌 ปัญหาที่ต้องการแก้ไข (Problem Statement)
> อธิบายปัญหาหรือคอขวดที่พบจริง เช่น ปัจจุบันต้องทำซ้ำด้วยมือหรืออ่านผลลัพธ์บนหน้าจอแคบได้ลำบาก

## 💡 แนวทางที่ต้องการ (Proposed Solution)
> อธิบายพฤติกรรมที่คาดหวัง รูปแบบ UI/API หรือ workflow ที่อยากให้เกิดขึ้น

## ✅ เกณฑ์ตรวจรับ (Acceptance Criteria)
- [ ] พฤติกรรมหลักทำงานครบตามเงื่อนไขที่กำหนด
- [ ] รองรับกรณี error / empty state / mobile viewport โดยไม่พัง
- [ ] มี unit test หรือ smoke check และอัปเดตเอกสารที่เกี่ยวข้อง

## 🎯 ประโยชน์ที่จะได้รับ (Impact)
- [ ] ลดเวลาหรือขั้นตอนการทำงานซ้ำ
- [ ] ปรับปรุง UX / ความอ่านง่าย / ประสิทธิภาพ
- [ ] เพิ่มความปลอดภัยหรือความเสถียรของระบบ

## ⚖️ ทางเลือกอื่น & ความเสี่ยง (Trade-offs)
- **ทางเลือกที่พิจารณา:**
- **ผลกระทบที่ต้องระวัง:** [ ] Breaking change  [ ] Env/Secret ใหม่  [ ] DB Migration  [ ] Cost/Quota

## 📋 ข้อมูลเพิ่มเติม
- **ลิงก์ / Mockup / PR ที่เกี่ยวข้อง:**
- **หมายเหตุ:**

---
<!-- 💡 ขอบคุณที่เสนอแนะ! ทีมจะคัดแยกและอัปเดตสถานะบนบอร์ดครับ -->

ตัวอย่างการกรอกจริง
# ✨ คำขอฟีเจอร์ใหม่

## 🏷️ Scope & Priority
- **Area:** [x] `Frontend` / `product.js`  [ ] Backend (FastAPI)  [ ] CI/CD (GitHub Actions)  [ ] Supabase / DB  [ ] Docker / Infra  [ ] Knowledge-base / Docs
- **Priority:** [x] P2 (Medium)  [ ] P1 (High)  [ ] P3 (Low)
- **Target Surface:** [ ] Desktop  [x] Mobile / Responsive  [ ] CLI / Automation  [ ] API

## 📌 ปัญหาที่ต้องการแก้ไข (Problem Statement)
> ข้อความ commit และ log ที่ยาวมากบนหน้า board/preview ทำให้ต้องเลื่อนแนวนอนบนมือถือและตรวจสอบ diff ช้า

## 💡 แนวทางที่ต้องการ (Proposed Solution)
> แสดงข้อความแบบย่อ (`line-clamp` / `break-words`) พร้อมปุ่มขยาย/ย่อ และปุ่มคัดลอกเฉพาะส่วนที่ต้องการ

## ✅ เกณฑ์ตรวจรับ (Acceptance Criteria)
- [ ] ไม่เกิด horizontal overflow ที่ความกว้าง `375px`
- [ ] กดขยาย/ย่อและคัดลอกข้อความได้โดยไม่กระทบ scroll ของหน้า
- [ ] ผ่าน lint และ responsive check ใน CI

## 🎯 ประโยชน์ที่จะได้รับ (Impact)
- [x] ลดเวลาหรือขั้นตอนการทำงานซ้ำ
- [x] ปรับปรุง UX / ความอ่านง่าย / ประสิทธิภาพ
- [ ] เพิ่มความปลอดภัยหรือความเสถียรของระบบ

## ⚖️ ทางเลือกอื่น & ความเสี่ยง (Trade-offs)
- **ทางเลือกที่พิจารณา:** ซ่อน commit message ทั้งหมด (ไม่เหมาะเพราะเสียบริบทตอน triage)
- **ผลกระทบที่ต้องระวัง:** [ ] Breaking change  [ ] Env/Secret ใหม่  [ ] DB Migration  [ ] Cost/Quota

## 📋 ข้อมูลเพิ่มเติม
- **ลิงก์ / Mockup / PR ที่เกี่ยวข้อง:** `#42`
- **หมายเหตุ:** อ้างอิงแนวทางเดียวกับ `CrystalCastle Board Flow`

ข้อควรระวังเพิ่มเติม
 * Issue Config (config.yml): หากใช้หลายเทมเพลตใน .github/ISSUE_TEMPLATE/ ควรมี config.yml เพื่อกำหนด blank_issues_enabled และลิงก์ไปที่ Knowledge-base/ ให้ชัดเจน
 * Label Sync: ตรวจว่า labels enhancement และ triage มีอยู่จริงใน repo เพื่อไม่ให้ workflow auto-label หรือ board automation ข้าม

