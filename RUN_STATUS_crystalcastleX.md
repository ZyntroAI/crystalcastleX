# CrystalCastleX — รายงานการ Clone และตรวจสอบการรันบนเครื่อง

วันที่: 2026-12-01 · เครื่อง: Windows (local PC) · Repo: [https://github.com/ZyntroAI/crystalcastleX](https://github.com/ZyntroAI/crystalcastleX)

## 1. ผลการ Clone



* โฟลเดอร์ปลายทาง: `crystalcastleX/` (ภายในโฟลเดอร์โปรเจกต์)

* วัตถุดิบจาก GitHub: รายการไฟล์ติดตามทั้งหมด 703 ไฟล์ / 148 โฟลเดอร์; ดึงสำเร็จ 703 ไฟล์จาก tarball `main`

* หมายเหตุขั้นตอน checkout: `git checkout` ติดขัดกับไฟล์ 3 รายการที่ตั้งชื่อไม่ถูกต้องบน Windows

  (มี `:` ในชื่อไฟล์ และมี Tab อยู่ในชื่อไฟล์) จึงใช้วิธีดึง tarball แล้วแตกไฟล์พร้อมแทนอักขระต้องห้ามด้วย `_` แทน


  * `docs/knowledge/🔄 ASCII Diagram: DevContainer Automation + Noti System.md`

  * `knowledge-base/DevOps/3.\tworkflows-crystalcastle-ci.md`

  * `knowledge-base/DevOps/github-actions/4.\ttroubleshooting-git-errors.md`

* ยังมี `.git/` (ดึงประวัติ commits มาแล้ว) แต่ working tree ถูกสร้างจาก tarball; `git status` จะแสดง diff จาก 3 ไฟล์ข้างต้น

## 2. เครื่องมือบนเครื่อง (ตรวจแล้ว)



| เครื่องมือ | เวอร์ชัน / สถานะ                           | ผล                                          |
| ---------- | ------------------------------------------ | ------------------------------------------- |
| git        | 2.45.1.windows.1                           | ใช้ได้                                      |
| Node.js    | v22.23.2 (ตรงตาม requirement `>=22`)       | ใช้ได้                                      |
| npm        | 10.9.8                                     | ใช้ได้                                      |
| pnpm       | ไม่ติดตั้ง                                 | ต้อง enable (ดูคำสั่งข้อ 5)                 |
| Python     | 3.14.7 (`python`) / pip ที่ `C:\Python315` | มีบางชุด; ไม่มี requirements จริงให้ติดตั้ง |
| Docker     | ไม่ได้ตรวจในรอบนี้                         | compose ต้องการ Docker Desktop              |

## 3. สิ่งที่ตรวจแล้วว่าทำงานได้จริง



1. **หน้า static ฝั่ง Frontend** (`Frontend/index.html` — Chart.js dashboard)

* ทดสอบด้วย `python -m http.server 8080 --directory Frontend` → เซิร์ฟเวอร์ตอบ `GET /index.html 200`

* รันเองได้ด้วยคำสั่ง:



```
python -m http.server 8080 --directory "crystalcastleX\Frontend"
# เปิด http://localhost:8080/index.html
```



1. **ไฟล์ปลีกย่อยที่เป็นตัวอย่าง snippet** เช่น `api/webhook/api-express.js` (Express listen :3000)

* เป็นตัวอย่างเล็ก ๆ ไม่ใช่ server หลัก; ต้องติดตั้ง `express` ก่อน และไม่มี package.json สำหรับโฟลเดอร์นี้

## 4. สิ่งที่ README/เอกสารอ้างว่ามี แต่ยังรันไม่ได้ (พร้อมหลักฐาน)



| ส่วนตาม README                                                                     | สภาพที่พบใน repo                                                                                                                                                      | สาเหตุที่รันไม่ได้                                                                                           |
| ---------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| FastAPI backend `uvicorn main:app --port 8000`, `/api/health`, Swagger `/api/docs` | ไม่มี `main.py`; Dockerfile สั่ง `uvicorn src.main:app` แต่ไม่มี `src/main.py`; `requirements.txt` มีข้อความเดียวคือ "Install dependencies"                           | โค้ด backend จริงไม่อยู่ใน repo; requirements ไม่ใช่รายการแพ็กเกจจริง                                        |
| Frontend Next.js (`pnpm dev`, `next dev`)                                          | `package.json` ระบุ next 16.4.5 + React 18.3.1 แต่ไม่มี `next.config.*`, ไม่มี `app/layout.tsx`, `pages/index.html` เป็น HTML ธรรมดา, มีไฟล์ Kotlin (.kt) ปนใน `app/` | โครงสร้าง Next.js ไม่ครบสำหรับ dev server; การติดตั้ง dependency จริง (pnpm install) ยังไม่แล้วเสร็จในรอบนี้ |
| Flask Google Drive PDF→HTML (`src/api/flask_pdf2htmlEX_drive/app.py`)              | `service_account.json` เป็นค่า placeholder; โค้ดเรียกใช้ binary `pdf2htmlEX` และเขียนที่ `/tmp/` (Unix path)                                                          | ต้องใช้ service account จริง, ติดตั้ง pdf2htmlEX, ปรับ path ให้ใช้บน Windows                                 |
| Supabase + PGVector + RAG/PKB, OpenAI/GROQ/FAL/PIKA keys                           | `.env.example` มีค่าว่าง/ข้อความ placeholder ทุก key; ไม่มี `.env`                                                                                                    | ต้องสมัคร Supabase และเติม API keys เอง                                                                      |
| `docker-compose.yml`                                                               | เป็นเทมเพลต stack Auth (Postgres 16, pgAdmin, Keycloak 26, Redis 7, Mailpit) ไม่มี service ของแอป และไม่ถูกเรียกจากโค้ด                                               | ต้องติดตั้ง Docker Desktop; compose นี้ไม่ใช่ตัวรันแอป CrystalCastleX โดยตรง                                 |
| 27 Features / 13+ API endpoints                                                    | โครงสร้างไฟล์ส่วนใหญ่เป็นเอกสาร, snippet, คำอธิบาย และ config CI; ไม่พบ code path ที่รวม endpoint เหล่านี้เข้าด้วยกัน                                                 | repo ยังเป็นชุดงานที่กำลังรวมกัน (work-in-progress) ไม่ใช่ผลิตภัณฑ์ที่ deploy ได้                            |

ข้อสังเกตเพิ่มเติม:



* บน GitHub คอมมิตล่าสุดแสดงสถานะ CI failure; ควรตรวจ GitHub Actions ก่อนนำไปใช้งานจริง

* โฟลเดอร์ซ้ำซ้อนหลายชุด เช่น `test/` `tests/` `__tests__/`, `Backend/` (มีแต่ README), `Frontend/`, `src/`, `app/`

* มีเครื่องมือคุณภาพติดมาด้วย: CodeQL, gitleaks, CodeRabbit, pre-commit, commitlint, Vitest, Playwright reporter

## 5. คำสั่งที่ต้องทำต่อเมื่อเครือข่ายพร้อมและมี keys

Frontend (Next.js):



```
cd crystalcastleX
corepack enable
corepack prepare pnpm@9.15.9 --activate
copy .env.example .env   # แล้วเติม NEXT_PUBLIC_SUPABASE_URL / ANON_KEY; ตั้ง NEXT_PUBLIC_USE_MOCK=true ทดสอบโหมด mock
pnpm install
pnpm dev
```

Backend FastAPI (ต้องมีโค้ด `main.py`/`src/main.py` จริงก่อน — ปัจจุบันยังไม่มี):



```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt   # requirements.txt ปัจจุบันยังไม่ใช่รายการแพ็กเกจจริง
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## 6. ข้อเสนอแนะขั้นถัดไป (เลือกได้)



1. สร้าง backend จริง: สร้าง `main.py` FastAPI พร้อม `/api/health`, `/api/docs`, `/api/rooms`, `/api/evidence` ตาม endpoint ใน README แล้วรันให้ผ่าน

2. ทำให้ Next.js รันได้: เพิ่ม `app/layout.tsx`, `next.config.mjs`, แยกไฟล์ Kotlin ออก, ติดตั้ง dependencies แล้วเปิด dev server

3. จัดระเบียบ repo: รวมโฟลเดอร์ซ้ำซ้อน, ลบไฟล์งานชั่วคราว/PDF/รูปที่อัปโหลดปนมา, เขียน README.md ที่ root ใหม่ให้ตรงกับโค้ดจริง

4. รีวิวความปลอดภัย: ตรวจ secrets ใน `.env.example`/ไฟล์ต่าง ๆ และแก้ CI ที่ failure

## 7. ผลงานรอบที่ 2 — FastAPI backend จริง (สร้างและทดสอบผ่านแล้ว)

ไฟล์ใหม่ / ที่เปลี่ยน:



* `src/main.py` — แอป FastAPI หลัก (CORS, endpoints, in-memory stores, helper components)

* `main.py` — shim สำหรับ `uvicorn main:app` (ตรงกับ `CMD` ใน Dockerfile)

* `requirements.txt` — รายการแพ็กเกจจริง (แทนข้อความ placeholder เดิม)

* `requirements.optional.txt` — supabase / openai / pgvector / tiktoken สำหรับ RAG ในภายหลัง

* `.env` — ค่า default การพัฒนา (C0 token, mock mode, คีย์ว่างรอเติม)

* `.venv/` — virtual environment ของโปรเจกต์

เวอร์ชันที่ติดตั้ง: fastapi 0.165.0 · uvicorn 0.55.0 · pydantic 2.14.4 · starlette 1.10.0 · python-dotenv 1.2.4

หมายเหตุพอร์ต: บนเครื่อง Windows พอร์ต 8000 ถูก OS block (`WinError 10013` reserved range) จึงทดสอบที่ `127.0.0.1:8123`; โค้ดยังคงใช้ 8000 ตาม README/Dockerfile สำหรับ container หรือ Linux

ผลทดสอบ (เซิร์ฟเวอร์ตอบจริงทุก endpoint):



| Method | Endpoint                          | Status | หมายเหตุ                                       |
| ------ | --------------------------------- | ------ | ---------------------------------------------- |
| GET    | `/`                               | 200    | ลิงก์ docs/health                              |
| GET    | `/api/health`                     | 200    | status ok + checks                             |
| GET    | `/api/version`                    | 200    | v2.8.0 Balanced Edition                        |
| GET    | `/api/feat`                       | 200    | feature catalog 6 กลุ่ม                        |
| GET    | `/api/rooms`                      | 200    | ห้องเริ่มต้น 2 ห้อง                            |
| POST   | `/api/rooms`                      | 201    | สร้างห้องใหม่                                  |
| GET    | `/api/evidence`                   | 200    | Evidence 5 ส่วน + records                      |
| POST   | `/api/evidence`                   | 201    | บันทึกหลักฐานใหม่                              |
| GET    | `/api/pkb`                        | 200    | สถานะ PKB/RAG standby                          |
| GET    | `/api/auth/status`                | 200    | สถานะ providers                                |
| GET    | `/api/gitignore`                  | 200    | template node/python/both                      |
| GET    | `/api/docs-fix`                   | 200    | เทียบ v1.5 → v2.8                              |
| GET    | `/api/docs`                       | 200    | Swagger UI                                     |
| GET    | `/api/redoc`                      | 200    | ReDoc                                          |
| GET    | `/api/openapi.json`               | 200    | OpenAPI schema                                 |
| GET    | `/api/c0` (มี header `X-C0-Gate`) | 200    | ผ่าน C0 Primary Gate                           |
| GET    | `/api/c0` (ไม่มี token)           | 401    | ปฏิเสธถูกต้อง                                  |
| POST   | `/api/shrink`                     | 200    | 193 chars → 90 chars (ratio 0.466)             |
| POST   | `/api/helping/code_check`         | 200    | 1 error (no-eval) + 1 warning (TODO), score 75 |
| POST   | `/api/eslint`                     | 200    | 1 error no-debugger + 1 warning no-console     |

วิธีรันซ้ำบนเครื่องนี้:



```
cd crystalcastleX
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8123
# Swagger UI: http://127.0.0.1:8123/api/docs  ·  ReDoc: /api/redoc  ·  Health: /api/health
# บน Linux/Docker ใช้ --port 8000 ตาม Dockerfile
```

ส่วนที่ยังเป็น mock: `rooms` และ `evidence` เก็บใน memory; PKB/RAG อยู่ในโหมด standby รอคีย์ Supabase/OpenAI — เติมใน `.env` แล้วติดตั้ง `requirements.optional.txt` เพื่อเชื่อมฐานข้อมูลและเวกเตอร์จริง

## 8. ผลงานรอบที่ 3 — ชั้นฐานข้อมูลจริง (Postgres/pgvector + Supabase adapter + RAG retrieval)

ไฟล์ใหม่ / ที่เปลี่ยน:

* `src/db.py` — persistence layer 3 ระดับ: Supabase Cloud → Postgres/pgvector (`psycopg[binary]`) → memory fallback; รัน DDL อัตโนมัติที่ startup; CRUD rooms/evidence; `ingest_document()` / `search_documents()`; embedding 256 มิติแบบ local hash
* `src/db_supabase.py` — adapter `supabase-py` แบบ lazy (ทำงานเมื่อมี `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY`)
* `db/schema.sql` — ตาราง `rooms` / `evidence` / `documents vector(256)`, ดัชนี HNSW cosine, ฟังก์ชัน `match_documents(q vector(256), k int)`
* `src/main.py` v2 — lifespan `init_db()`; endpoint ใหม่ `GET /api/db/status`, `POST /api/rag/ingest`, `POST /api/rag/search`; rooms/evidence/health/pkb เชื่อม persistence จริง
* `requirements.txt` เพิ่ม `psycopg[binary]>=3.2,<4.0` (ติดตั้ง psycopg 3.3.9 แล้วใน `.venv`)
* `scripts/start_pg.ps1` — สร้าง container `crystal-pg` จาก `pgvector/pgvector:pg16` อัตโนมัติ (user `crystal`, db `crystalcastle`, พอร์ต 5432)
* `scripts/probe_api.ps1` — probe ครบ endpoint รวม DB status และ RAG; log `.logs/api-probe-v2.json`
* `BACKEND_SETUP.md` — คู่มือต่อทั้ง local pgvector และ Supabase Cloud (pooler URL / REST adapter)
* `.env` — เพิ่มตัวอย่าง `DATABASE_URL` (local container และ Supabase pooler) แสดงความคิดเห็นไว้

ผลทดสอบบนเซิร์ฟเวอร์จริง (`127.0.0.1:8123`, `.venv` Python):

| Method | Endpoint | Status | ผล |
| --- | --- | --- | --- |
| GET | `/api/health` | 200 | `database: memory-fallback`, `rag: standby` |
| GET | `/api/db/status` | 200 | mode, DSN (ซ่อนรหัส), vector_dim=256, counts |
| GET | `/api/version` `/api/feat` `/api/pkb` `/api/auth/status` | 200 | เดิมทำงานครบ |
| GET | `/api/rooms` | 200 | seed 2 ห้อง |
| POST | `/api/rooms` | 201 | สร้างห้อง `qa-thai` |
| GET | `/api/evidence` | 200 | 5 ส่วน Evidence + records |
| POST | `/api/evidence` | 201 | บันทึกหลักฐานใหม่ |
| POST | `/api/rag/ingest` (×2) | 200 | เอกสาร "RAG basics" และ "Evidence five-part system" |
| POST | `/api/rag/search` | 200 | จัดอันดับ: RAG basics score 1.0 นำ, Evidence score 0.0 ตาม |
| POST | `/api/shrink` | 200 | helper เดิมทำงาน |
| GET | `/api/docs-fix` `/api/openapi.json` | 200 | |
| GET | `/api/c0` ไม่มี token | 401 | เคสปฏิเสธที่ตั้งใจ (นับเป็น fail ใน probe script แต่ถูกต้องตามออกแบบ) |
| GET | `/api/c0` header `X-C0-Gate` | 200 | ผ่าน gate |

สรุป probe: pass 17 / เคสคาด 401 หนึ่งรายการ; unit test ชั้น DB ใน fallback mode คืน seed rooms 2 และจัดอันดับผลค้นหาถูกต้อง (`RAG basics` 0.5 เหนือ `Evidence system` 0.0 ในการทดสอบตรงฟังก์ชัน)

สถานะฐานข้อมูลจริง (สำคัญ):

* ยังไม่มี Postgres server รันบนเครื่อง: ไม่มีไบนารี `psql`/`initdb`/`pg_ctl`, พอร์ต 5432 ไม่มี listener; Docker Desktop engine ไม่ขึ้นอัตโนมัติในโหมด headless — สคริปต์รอ engine ~8 นาทีแล้วบันทึก `ENGINE_TIMEOUT` ใน `.logs/docker-pg.log` (ต้องเปิด GUI กดยอมรับเงื่อนไข/ติดตั้ง WSL2 ครั้งแรกเอง)
* `GET /api/db/status` ปัจจุบัน: `mode = memory-fallback`, reason `postgres unavailable: connection timeout expired`, `supabase_cloud_configured = false` (ยังไม่ได้ใส่คีย์ Supabase จริง)
* โค้ด path ที่จะต่อฐานจริงพร้อมแล้ว: เมื่อ engine พร้อมรัน `scripts\start_pg.ps1` แล้ว restart backend → mode เปลี่ยนเป็น `postgres-pgvector` และ schema/ดัชนี/ฟังก์ชันถูกสร้างเอง; หรือวาง Supabase pooler connection string ใน `DATABASE_URL` ก็ใช้ code path pgvector เดียวกันทันที (ดู `BACKEND_SETUP.md` ข้อ ก./ข.)

สิ่งที่ต้องเติมจากผู้ใช้จึงจะเห็น mode `postgres-pgvector` / `supabase-cloud` จริง: (ก) เปิด Docker Desktop ให้ engine พร้อม แล้วรันสคริปต์, หรือ (ข) ส่ง Supabase project URL + service_role key / pooler connection string มาใส่ `.env`
