ปรับและพัฒนาเอกสาร Environment Variables – Crystal Castle ให้สแกนง่ายขึ้น มีตารางสรุปตัวแปร ชัดเจนเรื่องขอบเขต client/server ความจำเป็น (Required/Optional) ลำดับ failover ที่สอดคล้องกับเอกสารก่อนหน้า (รวม OPENAI_API_KEY หากใช้เป็น fallback ลำดับสาม) และมี .env.local.example พร้อมใช้งาน
# ⚙️ Environment Variables – Crystal Castle

คู่มืออ้างอิงตัวแปรสภาพแวดล้อม (Environment Variables) ของ **Crystal Castle** สำหรับอธิบายหน้าที่ ขอบเขตฝั่ง Client/Server สถานะความจำเป็น แหล่งขอคีย์ และผลกระทบหากไม่ได้ตั้งค่า

---

## 📊 Quick Matrix

| Variable | Scope | Required | Purpose | Impact if Missing |
| --- | --- | --- | --- | --- |
| `NEXT_PUBLIC_SUPABASE_URL` | Client | Required | URL ของ Supabase project | เชื่อมต่อฐานข้อมูลและ storage ไม่ได้ |
| `NEXT_PUBLIC_SUPABASE_ANON_KEY` | Client | Required | Public anon key สำหรับ client | อัปโหลด/ดึงข้อมูลผ่าน storage ไม่ได้ |
| `SUPABASE_SERVICE_ROLE_KEY` | Server only | Conditional | คีย์สิทธิ์สูงสำหรับ server routes | API routes ที่จัดการ artifact ล้มเหลว |
| `GROQ_API_KEY` | Server only | Recommended | สร้าง prompt/caption (ลำดับหลัก) | ฟีเจอร์ AI prompt/caption ไม่ทำงาน |
| `GEMINI_API_KEY` | Server only | Optional | Fallback เมื่อ Groq ล่ม | ไม่มี fallback ขั้นที่ 1 |
| `OPENAI_API_KEY` | Server only | Optional | Fallback สุดท้ายตาม gateway chain | ไม่มี fallback ขั้นที่ 2 (หากเปิดใช้ใน gateway) |
| `FAL_KEY` | Server only | At least 1* | Video engine (FAL Kling) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `MAGIC_HOUR_API_KEY` | Server only | At least 1* | Video engine (Magic Hour) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `RUNWAYML_API_SECRET` | Server only | At least 1* | Video engine (RunwayML) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `PIKA_API_KEY` | Server only | At least 1* | Video engine (Pika) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `NEXA_API_KEY` | Server only | At least 1* | Video engine (Nexa) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `WAVESPEED_API_KEY` | Server only | At least 1* | Video engine (Wavespeed) | สร้างวิดีโอ AI ไม่ได้หากไม่มี engine ใดเลย |
| `NEXT_PUBLIC_USE_MOCK` | Client | Optional | เปิดโหมดจำลอง (`true`/`false`) | ใช้ API/เครดิตจริงตามค่าเริ่มต้น |

> \*ต้องมีอย่างน้อย 1 คีย์จากกลุ่ม Video Engine (เว้นแต่รันใน Mock Mode)

---

## 🔑 Supabase
- **`NEXT_PUBLIC_SUPABASE_URL`** — ตัวอย่าง: `https://xyzcompany.supabase.co` ใช้เชื่อมฐานข้อมูลและ storage ฝั่ง client; หากขาดจะเชื่อมต่อ Supabase ไม่ได้
- **`NEXT_PUBLIC_SUPABASE_ANON_KEY`** — Public key สำหรับงานฝั่ง client ร่วมกับ URL; หากขาดฟีเจอร์อัปโหลด/ดึงข้อมูล storage จะไม่ทำงาน
- **`SUPABASE_SERVICE_ROLE_KEY`** — คีย์สิทธิ์สูงสำหรับ API routes ฝั่ง server เท่านั้น (เช่น artifact management); ห้ามนำไปฝังฝั่ง client และหากขาดบาง route จะล้มเหลว

---

## 🤖 AI Prompt / Caption & Failover
- **`GROQ_API_KEY`** — Provider หลักสำหรับสร้าง prompt/caption; หากขาดฟีเจอร์นี้จะไม่ทำงาน
- **`GEMINI_API_KEY`** — Fallback ลำดับแรกเมื่อ Groq ขัดข้อง; แนะนำให้ตั้งค่าเพื่อลด downtime
- **`OPENAI_API_KEY`** — รองรับตามแนวทาง AI Gateway (`Groq -> Gemini -> OpenAI`) หากโค้ดฝั่ง gateway เปิดใช้งานตัวแปรนี้

---

## 🎬 Video Engine Keys
ต้องตั้งค่าอย่างน้อย 1 ตัวแปรเพื่อให้สร้างวิดีโอ AI ได้จริง:
- `FAL_KEY` (FAL Kling)
- `MAGIC_HOUR_API_KEY` (Magic Hour)
- `RUNWAYML_API_SECRET` (RunwayML)
- `PIKA_API_KEY` (Pika)
- `NEXA_API_KEY` (Nexa)
- `WAVESPEED_API_KEY` (Wavespeed)

---

## 🧪 Development / Mock Mode
- **`NEXT_PUBLIC_USE_MOCK=true`** — ใช้ fake video files และ prompt templates แทนการเรียก API จริง เหมาะกับ local dev และ CI/CD
- **ข้อควรระวัง:** เมื่อเปิดใช้งาน UI จะแสดง badge `MOCK MODE` และควรปิด (`false` หรือไม่ตั้งค่า) ใน production

---

## 📄 Starter `.env.local.example`

```env
# Supabase
NEXT_PUBLIC_SUPABASE_URL=[https://xyzcompany.supabase.co](https://xyzcompany.supabase.co)
NEXT_PUBLIC_SUPABASE_ANON_KEY=
SUPABASE_SERVICE_ROLE_KEY=

# AI Text / Failover
GROQ_API_KEY=
GEMINI_API_KEY=
OPENAI_API_KEY=

# Video Engines (at least one required outside mock mode)
FAL_KEY=
MAGIC_HOUR_API_KEY=
RUNWAYML_API_SECRET=
PIKA_API_KEY=
NEXA_API_KEY=
WAVESPEED_API_KEY=

# Dev / Mock
NEXT_PUBLIC_USE_MOCK=false

📌 วิธีขอ API Keys
 * Supabase: https://supabase.com
 * Groq: https://groq.com
 * Gemini: https://ai.google.dev
 * Video Engines (FAL, Magic Hour, RunwayML, Pika, Nexa, Wavespeed): สมัครและรับคีย์จากคอนโซลของแต่ละผู้ให้บริการที่เลือกใช้
🛡️ Security & Governance
 * ห้าม commit .env.local หรือคีย์จริงลง Git repository
 * จัดการค่า production/preview ที่ Vercel Dashboard -> Project Settings -> Environment Variables
 * แยกขอบเขตให้ชัดเจน: NEXT_PUBLIC_* เปิดเผยต่อ browser ได้ ส่วนคีย์ที่ไม่มี prefix ให้ใช้เฉพาะ server runtime
 * ตรวจการหมุนคีย์ (rotation) และสิทธิ์การเข้าถึงตามนโยบายความปลอดภัยของทีม
📖 Reference
 * [suspicious link removed] — Privacy policy enforcement
 * docs/privacy.md — Transparency document
 * [suspicious link removed] — Contributor onboarding & governance (ตรวจชื่อไฟล์จริงใน repo ให้ตรงกับ Contribute.md หรือ CONTRIBUTING.md)

### สิ่งที่พัฒนาเพิ่มจากต้นฉบับ
* **เพิ่ม Quick Matrix:** ช่วยให้ dev/reviewer เช็ก Scope, Required และ Impact ได้ในตารางเดียว
* **เชื่อมกับ Gateway Failover:** เพิ่ม `OPENAI_API_KEY` เป็นตัวเลือกอ้างอิงให้สอดคล้องกับลำดับ `Groq -> Gemini -> OpenAI` พร้อมย้ำว่าให้เช็กกับโค้ดจริงก่อน
* **เพิ่ม `.env.local.example` และแก้ลิงก์อ้างอิง:** ลดเวลา setup ในเครื่องใหม่และใส่จุดสังเกตเรื่องตัวพิมพ์ใหญ่-เล็กของชื่อไฟล์ `CONTRIBUTING.md`

