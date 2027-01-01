# CrystalCastleX API

FastAPI backend สำหรับจัดการห้องสนทนา ระบบหลักฐาน (Evidence) และ RAG ค้นหาเอกสารด้วยเวกเตอร์
รองรับฐานข้อมูล 3 ระดับ: Postgres/pgvector, Supabase Cloud, และ memory fallback เมื่อยังไม่มีฐานข้อมูล

> สถานะปัจจุบัน: backend รันจริงและทดสอบ endpoint ผ่านแล้วในโหมด memory fallback
> ฐานข้อมูลจริงจะเปิดใช้เมื่อมี Postgres/pgvector หรือ Supabase credentials (ดูหัวข้อฐานข้อมูล)

## สถาปัตยกรรม

```text
┌─────────────────────────────────────────────────────────────────┐
│ Clients                                                          │
│ Browser · curl · static web UI                                   │
│ Swagger UI /api/docs · ReDoc /api/redoc                          │
└───────────────────────────────┬─────────────────────────────────┘
                                │ HTTP/JSON; header X-C0-Gate on /api/c0
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ FastAPI app — src/main.py (uvicorn main:app)                    │
│ CORS middleware · lifespan calls init_db() on startup            │
│ Routes: Health · C0 Gate · Rooms · Evidence · RAG · Helping     │
└───────────────────────────────┬─────────────────────────────────┘
                                │ persistence calls
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ Persistence layer — src/db.py                                    │
│ local-hash-256 embeddings · ingest_document() · search_documents()│
│ Storage: Postgres/pgvector → memory fallback                     │
│ Optional: Supabase REST adapter (db_supabase.py)                 │
└───────────────┬───────────────────────────────┬───────────────────┘
                │                               │
                ▼                               ▼
┌───────────────────────────┐   ┌───────────────────────────────────┐
│ Supabase Cloud            │   │ Local Postgres + pgvector         │
│ db_supabase.py (optional) │   │ container: crystal-pg            │
│ REST: rooms / evidence    │   │ documents vector(256) + HNSW      │
└───────────────────────────┘   │ match_documents() via psycopg 3   │
                                └───────────────────────────────────┘
```

ลำดับการเลือกแหล่งข้อมูลในโค้ดจริง:

```text
Startup / request
       │
       ▼
 init_db() / db.*() in src/db.py
       │
       ├─ read SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY
       │        └─ both present → db_supabase.py marked available
       │
       └─ try DATABASE_URL (local container or Supabase pooler)
                ├─ reachable → psycopg 3 connects; apply db/schema.sql
                └─ unreachable → memory fallback (in-process lists)
```

`DATABASE_URL` ชี้ local pgvector container หรือ Supabase Postgres pooler ก็ใช้ code path psycopg/pgvector เดียวกัน ส่วน `db_supabase.py` เป็น adapter เสริมผ่าน REST API เมื่อมี service role key

## ความต้องการ

- Python 3.11 ขึ้นไป (เครื่องพัฒนานี้ทดสอบด้วย Python 3.14)
- `pip` และ virtual environment
- ไม่บังคับต้องใช้ Node.js สำหรับ backend
- สำหรับฐานข้อมูลจริง: Docker Desktop (local pgvector) หรือ Supabase project

## เริ่มใช้งาน

Windows PowerShell:

```powershell
cd crystalcastleX
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --host 127.0.0.1 --port 8123
```

Linux/macOS:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --host 0.0.0.0 --port 8000
```

บนเครื่อง Windows บางเครื่องพอร์ต 8000 ถูก OS จอง (`WinError 10013`); ใช้พอร์ต 8123 ในการทดสอบโลคัล ส่วนโค้ดและ Dockerfile ยังคงใช้ 8000

หลังเซิร์ฟเวอร์เริ่มทำงาน:

| ที่อยู่ | ใช้ตรวจสอบ |
| --- | --- |
| `http://127.0.0.1:8123/api/docs` | Swagger UI |
| `http://127.0.0.1:8123/api/redoc` | ReDoc |
| `http://127.0.0.1:8123/api/health` | สถานะระบบ |
| `http://127.0.0.1:8123/api/db/status` | โหมดฐานข้อมูลปัจจุบัน |
| `http://127.0.0.1:8123/api/openapi.json` | OpenAPI schema |

รันชุดทดสอบ endpoint อัตโนมัติ:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\probe_api.ps1 -Base http://127.0.0.1:8123
```

## โครงสร้างโปรเจกต์

```
crystalcastleX/
├─ main.py                 # shim สำหรับ `uvicorn main:app`
├─ src/
│  ├─ main.py              # FastAPI app และ endpoints
│  ├─ db.py                # persistence 3 ระดับ, embedding, ingest/search
│  └─ db_supabase.py       # adapter แบบ optional สำหรับ Supabase REST API
├─ db/
│  └─ schema.sql           # ตาราง rooms/evidence/documents, HNSW, match_documents()
├─ scripts/
│  ├─ start_pg.ps1         # สร้าง container Postgres + pgvector ในเครื่อง
│  └─ probe_api.ps1        # ทดสอบ endpoint รวม DB status และ RAG
├─ requirements.txt        # dependencies หลัก
├─ requirements.optional.txt# supabase/openai/pgvector/tiktoken
├─ .env                    # ค่าพัฒนาในเครื่อง (ไม่ commit ข้อมูลลับ)
├─ BACKEND_SETUP.md        # คู่มือต่อฐานข้อมูลโดยละเอียด
└─ docs/, knowledge-base/, Frontend/, api/  # เอกสารและวัสดุอ้างอิงเดิมของ repo
```

## ฐานข้อมูลและ RAG

`src/db.py` เลือกแหล่งข้อมูลอัตโนมัติ:

1. **Supabase REST adapter** — ทำงานเมื่อตั้ง `SUPABASE_URL` และ `SUPABASE_SERVICE_ROLE_KEY`
2. **Postgres + pgvector** — ใช้ `DATABASE_URL` (psycopg 3); ใช้ได้ทั้ง container ในเครื่องและ Supabase pooler
3. **Memory fallback** — ยังให้ API ทำงานครบ แต่ข้อมูลหายเมื่อเซิร์ฟเวอร์หยุด

เมื่อเชื่อม Postgres สำเร็จ `init_db()` จะสร้างส่วนตาราง ดัชนี HNSW และฟังก์ชันค้นหาเวกเตอร์เองตาม `db/schema.sql`

### Local Postgres + pgvector

ต้องเปิด Docker Desktop ให้ engine พร้อมก่อน (การเปิดครั้งแรกอาจต้องกดยอมรับเงื่อนไขใน GUI) จากนั้น:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_pg.ps1
```

สคริปต์สร้าง container ชื่อ `crystal-pg` จาก image `pgvector/pgvector:pg16` ด้วย:

- user: `crystal`
- password: `crystalpass`
- database: `crystalcastle`
- port: `5432:5432`

หลังรัน container ให้ restart backend แล้วตรวจ `GET /api/db/status`; ค่า `mode` ควรเป็น `postgres-pgvector`

### Supabase Cloud

ทางที่ใช้ RAG code path เดียวกับ local Postgres:

1. เปิด SQL editor ใน Supabase แล้วรัน `db/schema.sql` (รวม `CREATE EXTENSION IF NOT EXISTS vector`)
2. คัดลอก Connection string (URI) จาก Settings → Database
3. ตั้งใน `.env`:

```env
DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
```

ทาง REST adapter (สำหรับ `rooms`/`evidence` ผ่าน supabase-py):

```env
SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service_role key>
```

```bash
pip install -r requirements.optional.txt
```

### RAG ingest และ search

```http
POST /api/rag/ingest
{ "title": "RAG basics", "content": "...", "source": "docs/README.md" }

POST /api/rag/search
{ "query": "Retrieval vector", "top_k": 3 }
```

embedding เริ่มต้นเป็น `local-hash-256` (กำหนดเอง, ไม่ต้องใช้ API ภายนอก) การค้นหาบน Postgres ใช้ HNSW cosine similarity ผ่านฟังก์ชัน `match_documents()` การสลับไปใช้ OpenAI embedding ทำได้โดยติดตั้ง `requirements.optional.txt` และแก้ฟังก์ชัน `embed()` ใน `src/db.py` โดยไม่เปลี่ยน interface ของ ingest/search

## ตัวแปรสภาพแวดล้อม

| ตัวแปร | จำเป็น | คำอธิบาย |
| --- | --- | --- |
| `C0_GATE_TOKEN` / `X_API_KEY` | ไม่จำเป็น | token สำหรับ header `X-C0-Gate`; ค่าเริ่มต้น `local-dev-key` |
| `DATABASE_URL` | ไม่จำเป็น | DSN ของ Postgres/pgvector; ค่าเริ่มต้นชี้ที่ local container |
| `SUPABASE_URL` หรือ `NEXT_PUBLIC_SUPABASE_URL` | ไม่จำเป็น | URL ของ Supabase project สำหรับ REST adapter |
| `SUPABASE_SERVICE_ROLE_KEY` | ไม่จำเป็น | service_role key สำหรับฝั่ง server |
| `OPENAI_API_KEY` | ไม่จำเป็น | สำหรับอนาคตการใช้ OpenAI embedding |
| `OBSIDIAN_VAULT_PATH` | ไม่จำเป็น | path ของ Obsidian vault สำหรับ PKB sync ในภายหลัง |
| `NEXT_PUBLIC_USE_MOCK` | ไม่จำเป็น | โหมด mock สำหรับ frontend |

คัดลอก `.env.example` เป็น `.env` ก่อนเติมค่าจริง และห้าม commit ไฟล์ `.env`

## API Endpoints

### Meta, Health และ Gate

| Method | Path | คำอธิบาย |
| --- | --- | --- |
| GET | `/` | ลิงก์ไปยัง docs และ health |
| GET | `/api/health` | สถานะ API, ฐานข้อมูล, RAG |
| GET | `/api/c0` | C0 Primary Gate; ต้องมี header `X-C0-Gate` |
| GET | `/api/version` | เวอร์ชันแอปปัจจุบัน |
| GET | `/api/db/status` | โหมดฐานข้อมูล, DSN ที่ซ่อนรหัส, จำนวน records |
| GET | `/api/auth/status` | สถานะ provider |

### Knowledge, Rooms และ Evidence

| Method | Path | คำอธิบาย |
| --- | --- | --- |
| GET | `/api/feat` | รายการฟีเจอร์ตามหมวดหมู่ |
| GET | `/api/pkb` | สถานะ PKB/RAG และฐานข้อมูล |
| GET | `/api/rooms` | รายการห้องสนทนา |
| POST | `/api/rooms` | สร้างห้อง; body `{ "name": "...", "topic": "..." }` |
| GET | `/api/evidence` | ระบบหลักฐาน 5 ส่วนและ records |
| POST | `/api/evidence` | บันทึกหลักฐาน; body `{ "content", "source", "credibility" }` |

### RAG

| Method | Path | คำอธิบาย |
| --- | --- | --- |
| POST | `/api/rag/ingest` | บันทึกเอกสารพร้อม embedding |
| POST | `/api/rag/search` | ค้นหาเอกสารที่คล้ายคำถามมากที่สุด |

### Helping Components และ Docs

| Method | Path | คำอธิบาย |
| --- | --- | --- |
| POST | `/api/shrink` | ย่อเนื้อหาตามจำนวนประโยค |
| POST | `/api/helping/{task}` | `shrink`, `refine`, `code_check`, `docs_polish`, `gitignore_gen`, `eslint_scan` |
| POST | `/api/eslint` | ตรวจโค้ด JavaScript ในรูปแบบ inline |
| GET | `/api/gitignore?stack=node|python|both` | สร้างเนื้อหา `.gitignore` |
| GET | `/api/docs-fix` | เทียบฟีเจอร์/endpoint เก่าและใหม่ |
| GET | `/api/docs` | Swagger UI |
| GET | `/api/redoc` | ReDoc |

ตัวอย่างเรียก C0 gate:

```powershell
curl.exe http://127.0.0.1:8123/api/c0 -H "X-C0-Gate: local-dev-key"
```

ไม่ส่ง token จะได้ `401`

## ตรวจสอบสถานะฐานข้อมูล

`GET /api/db/status` ในโหมด memory fallback:

```json
{
  "mode": "memory-fallback",
  "reason": "postgres unavailable: connection timeout expired",
  "vector_dim": 256,
  "counts": { "rooms": 2, "evidence": 0, "documents": 0 }
}
```

เมื่อเชื่อม Postgres/pgvector สำเร็จค่าคาดหวัง:

```json
{
  "mode": "postgres-pgvector",
  "reason": "connected",
  "counts": { "rooms": 2, "evidence": 0, "documents": 0 }
}
```

## หมายเหตุการพัฒนา

- ข้อมูลใน memory fallback ไม่คงอยู่หลังหยุดเซิร์ฟเวอร์; ใช้ฐานข้อมูลจริงสำหรับการใช้งานต่อเนื่อง
- โค้ดเดิมของ repo มีส่วนของ Next.js, static pages, เอกสาร Obsidian และตัวอย่าง helper อื่นๆ ที่ยังไม่ถูกรวมเข้ากับ backend นี้
- รายละเอียดการต่อ Supabase และการแก้ปัญหา Docker engine อยู่ใน `BACKEND_SETUP.md`
- ดู `SECURITY.md` และ `CONTRIBUTING.md` ก่อนส่งการเปลี่ยนแปลงกลับเข้า repo

## Governance, CI/CD และ Health Contract

- **Health Check Standard:** `GET /api/health` ต้องคืน `200`, `status: "ok"`, `sha` (commit/build SHA), และ header `Cache-Control: no-store` เพื่อใช้ตรวจ SHA parity และกัน edge cache ค้างหลัง deploy
- **Workflows:**
  - `ci.yml` — ตรวจ `ruff`, `pyright`, `pytest`, `pnpm`/`turbo`, repo guards และ PR checklist
  - `docs-validate.yml` — ตรวจเอกสารใน PR และมี scheduled job แยกสำหรับ audit ลิงก์ทั้ง repo
  - `sync-after-merge.yml` — sync หลัง merge บน `main`, deploy และรัน post-deploy smoke test
  - `pr-status-report.yml` — สรุปสถานะ OPEN PR (แยก Draft กับ Ready-for-Review)
- **เอกสารกำกับดูแล:** ดู [CONTRIBUTING.md](./CONTRIBUTING.md), [SECURITY.md](./SECURITY.md), [CHANGELOG.md](./CHANGELOG.md) และ `.github/CODEOWNERS`


## License

อ้างอิงจากไฟล์ [`LICENSE`](./LICENSE) ในโปรเจกต์

# เรียก C0 Gate (ไม่ส่ง header จะได้ 401)
curl.exe -sS http://127.0.0.1:8123/api/c0 -H "X-C0-Gate: local-dev-key"

ร่าง README.md ที่ส่งมาค่อนข้างครบแล้ว แต่ยังค้างจุดขัดเกลาอยู่ 2–3 จุด (เช่น ท่อน # เรียก C0 Gate... หลุดลงไปอยู่ล่างสุดนอกหัวข้อและนอก code block, ความสอดคล้องของ Python version ใน CI กับคำอธิบาย, และลิงก์ภายในที่ควรตรวจให้ตรงกับไฟล์จริง)
จุดที่ต้องแก้ในฉบับนี้
 * ย้ายคำสั่ง curl.exe กลับเข้าไปในหัวข้อ API Endpoints: ตอนนี้บรรทัด # เรียก C0 Gate... ไปอยู่ท้ายสุดหลัง ## License ทำให้โครงสร้างเอกสารขาดความต่อเนื่อง
 * ทำให้เวอร์ชัน Python ชัดเจน: คงหมายเหตุว่า local เคยเทสต์กับ Python 3.14 ได้ แต่ระบุให้ชัดว่า CI/workflows ใช้ Python 3.12 (หรือตามที่ตั้งใน setup-python) เพื่อไม่ให้คนอ่านสับสน
 * เพิ่มตัวอย่าง payload ของ /api/health: ใส่ตัวอย่าง JSON ที่มี status, ok, sha และ header Cache-Control: no-store ไว้ให้ตรงกับ smoke test
README.md (ฉบับจัดระเบียบพร้อมใช้)
# CrystalCastleX API

FastAPI backend สำหรับจัดการห้องสนทนา ระบบหลักฐาน (Evidence) และ RAG ค้นหาเอกสารด้วยเวกเตอร์
รองรับฐานข้อมูล 3 ระดับ: Postgres/pgvector, Supabase Cloud และ memory fallback เมื่อยังไม่มีฐานข้อมูล

> สถานะปัจจุบัน: backend รันจริงและทดสอบ endpoint ผ่านแล้วในโหมด memory fallback
> ฐานข้อมูลจริงจะเปิดใช้เมื่อมี Postgres/pgvector หรือ Supabase credentials (ดูหัวข้อฐานข้อมูล)

## สถาปัตยกรรม

```text
┌─────────────────────────────────────────────────────────────────┐
│ Clients                                                         │
│ Browser · curl · static web UI                                  │
│ Swagger UI /api/docs · ReDoc /api/redoc                         │
└───────────────────────────────┬─────────────────────────────────┘
                                │ HTTP/JSON; header X-C0-Gate on /api/c0
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ FastAPI app — src/main.py (uvicorn main:app)                    │
│ CORS middleware · lifespan calls init_db() on startup           │
│ Routes: Health · C0 Gate · Rooms · Evidence · RAG · Helping     │
└───────────────────────────────┬─────────────────────────────────┘
                                │ persistence calls
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│ Persistence layer — src/db.py                                   │
│ local-hash-256 embeddings · ingest_document() · search_documents()│
│ Storage: Postgres/pgvector → memory fallback                    │
│ Optional: Supabase REST adapter (db_supabase.py)                │
└───────────────┬───────────────────────────────┬─────────────────┘
                │                               │
                ▼                               ▼
┌───────────────────────────┐   ┌─────────────────────────────────┐
│ Supabase Cloud            │   │ Local Postgres + pgvector       │
│ db_supabase.py (optional) │   │ container: crystal-pg           │
│ REST: rooms / evidence    │   │ documents vector(256) + HNSW    │
└───────────────────────────┘   │ match_documents() via psycopg 3 │
                                └─────────────────────────────────┘

ลำดับการเลือกแหล่งข้อมูลในโค้ดจริง:
Startup / request
       │
       ▼
 init_db() / db.*() in src/db.py
       │
       ├─ read SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY
       │        └─ both present → db_supabase.py marked available
       │
       └─ try DATABASE_URL (local container or Supabase pooler)
                ├─ reachable → psycopg 3 connects; apply db/schema.sql
                └─ unreachable → memory fallback (in-process lists)

DATABASE_URL ชี้ local pgvector container หรือ Supabase Postgres pooler ก็ใช้ code path psycopg/pgvector เดียวกัน ส่วน db_supabase.py เป็น adapter เสริมผ่าน REST API เมื่อมี service role key
ความต้องการ
 * Python 3.11 ขึ้นไป (แนะนำ 3.12 ให้ตรงกับ CI; เครื่องพัฒนานี้ทดสอบด้วย Python 3.14)
 * pip และ virtual environment
 * ไม่บังคับต้องใช้ Node.js สำหรับ backend
 * สำหรับฐานข้อมูลจริง: Docker Desktop (local pgvector) หรือ Supabase project
เริ่มใช้งาน
Windows PowerShell:
cd crystalcastleX
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --host 127.0.0.1 --port 8123

Linux/macOS:
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn main:app --host 0.0.0.0 --port 8000

บนเครื่อง Windows บางเครื่องพอร์ต 8000 ถูก OS จอง (WinError 10013); ใช้พอร์ต 8123 ในการทดสอบโลคัล ส่วนโค้ดและ Dockerfile ยังคงใช้ 8000
หลังเซิร์ฟเวอร์เริ่มทำงาน:
| ที่อยู่ | ใช้ตรวจสอบ |
|---|---|
| http://127.0.0.1:8123/api/docs | Swagger UI |
| http://127.0.0.1:8123/api/redoc | ReDoc |
| http://127.0.0.1:8123/api/health | สถานะระบบ |
| http://127.0.0.1:8123/api/db/status | โหมดฐานข้อมูลปัจจุบัน |
| http://127.0.0.1:8123/api/openapi.json | OpenAPI schema |
รันชุดทดสอบ endpoint อัตโนมัติ:
powershell -ExecutionPolicy Bypass -File scripts\probe_api.ps1 -Base [http://127.0.0.1:8123](http://127.0.0.1:8123)

โครงสร้างโปรเจกต์
crystalcastleX/
├─ main.py                  # shim สำหรับ `uvicorn main:app`
├─ src/
│  ├─ main.py               # FastAPI app และ endpoints
│  ├─ db.py                 # persistence 3 ระดับ, embedding, ingest/search
│  └─ db_supabase.py        # adapter แบบ optional สำหรับ Supabase REST API
├─ db/
│  └─ schema.sql            # ตาราง rooms/evidence/documents, HNSW, match_documents()
├─ scripts/
│  ├─ start_pg.ps1          # สร้าง container Postgres + pgvector ในเครื่อง
│  └─ probe_api.ps1         # ทดสอบ endpoint รวม DB status และ RAG
├─ requirements.txt         # dependencies หลัก
├─ requirements.optional.txt# supabase/openai/pgvector/tiktoken
├─ .env                     # ค่าพัฒนาในเครื่อง (ไม่ commit ข้อมูลลับ)
├─ BACKEND_SETUP.md         # คู่มือต่อฐานข้อมูลโดยละเอียด
└─ docs/, knowledge-base/, Frontend/, api/  # เอกสารและวัสดุอ้างอิงเดิมของ repo

ฐานข้อมูลและ RAG
src/db.py เลือกแหล่งข้อมูลอัตโนมัติ:
 * Supabase REST adapter — ทำงานเมื่อตั้ง SUPABASE_URL และ SUPABASE_SERVICE_ROLE_KEY
 * Postgres + pgvector — ใช้ DATABASE_URL (psycopg 3); ใช้ได้ทั้ง container ในเครื่องและ Supabase pooler
 * Memory fallback — ยังให้ API ทำงานครบ แต่ข้อมูลหายเมื่อเซิร์ฟเวอร์หยุด
เมื่อเชื่อม Postgres สำเร็จ init_db() จะสร้างส่วนตาราง ดัชนี HNSW และฟังก์ชันค้นหาเวกเตอร์เองตาม db/schema.sql
Local Postgres + pgvector
ต้องเปิด Docker Desktop ให้ engine พร้อมก่อน (การเปิดครั้งแรกอาจต้องกดยอมรับเงื่อนไขใน GUI) จากนั้น:
powershell -ExecutionPolicy Bypass -File scripts\start_pg.ps1

สคริปต์สร้าง container ชื่อ crystal-pg จาก image pgvector/pgvector:pg16 ด้วย:
 * user: crystal
 * password: crystalpass
 * database: crystalcastle
 * port: 5432:5432
หลังรัน container ให้ restart backend แล้วตรวจ GET /api/db/status; ค่า mode ควรเป็น postgres-pgvector
Supabase Cloud
ทางที่ใช้ RAG code path เดียวกับ local Postgres:
 * เปิด SQL editor ใน Supabase แล้วรัน db/schema.sql (รวม CREATE EXTENSION IF NOT EXISTS vector)
 * คัดลอก Connection string (URI) จาก Settings → Database
 * ตั้งใน .env:
DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>[.pooler.supabase.com:5432/postgres](https://.pooler.supabase.com:5432/postgres)

ทาง REST adapter (สำหรับ rooms/evidence ผ่าน supabase-py):
SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service_role key>

pip install -r requirements.optional.txt

RAG ingest และ search
POST /api/rag/ingest
{ "title": "RAG basics", "content": "...", "source": "docs/README.md" }

POST /api/rag/search
{ "query": "Retrieval vector", "top_k": 3 }

embedding เริ่มต้นเป็น local-hash-256 (กำหนดเอง, ไม่ต้องใช้ API ภายนอก) การค้นหาบน Postgres ใช้ HNSW cosine similarity ผ่านฟังก์ชัน match_documents() การสลับไปใช้ OpenAI embedding ทำได้โดยติดตั้ง requirements.optional.txt และแก้ฟังก์ชัน embed() ใน src/db.py โดยไม่เปลี่ยน interface ของ ingest/search
ตัวแปรสภาพแวดล้อม
| ตัวแปร | จำเป็น | คำอธิบาย |
|---|---|---|
| C0_GATE_TOKEN / X_API_KEY | ไม่จำเป็น | token สำหรับ header X-C0-Gate; ค่าเริ่มต้น local-dev-key (ควรเปลี่ยนนอกเครื่อง) |
| DATABASE_URL | ไม่จำเป็น | DSN ของ Postgres/pgvector; ค่าเริ่มต้นชี้ที่ local container |
| SUPABASE_URL หรือ NEXT_PUBLIC_SUPABASE_URL | ไม่จำเป็น | URL ของ Supabase project สำหรับ REST adapter |
| SUPABASE_SERVICE_ROLE_KEY | ไม่จำเป็น | service_role key สำหรับฝั่ง server เท่านั้น |
| OPENAI_API_KEY | ไม่จำเป็น | สำหรับอนาคตการใช้ OpenAI embedding |
| OBSIDIAN_VAULT_PATH | ไม่จำเป็น | path ของ Obsidian vault สำหรับ PKB sync ในภายหลัง |
| NEXT_PUBLIC_USE_MOCK | ไม่จำเป็น | โหมด mock สำหรับ frontend |
คัดลอก .env.example เป็น .env ก่อนเติมค่าจริง และห้าม commit ไฟล์ .env
API Endpoints
Meta, Health และ Gate
| Method | Path | คำอธิบาย |
|---|---|---|
| GET | / | ลิงก์ไปยัง docs และ health |
| GET | /api/health | สถานะ API, ฐานข้อมูล, RAG, SHA และ headers กัน cache |
| GET | /api/c0 | C0 Primary Gate; ต้องมี header X-C0-Gate |
| GET | /api/version | เวอร์ชันแอปปัจจุบัน |
| GET | /api/db/status | โหมดฐานข้อมูล, DSN ที่ซ่อนรหัส, จำนวน records |
| GET | /api/auth/status | สถานะ provider |
Knowledge, Rooms และ Evidence
| Method | Path | คำอธิบาย |
|---|---|---|
| GET | /api/feat | รายการฟีเจอร์ตามหมวดหมู่ |
| GET | /api/pkb | สถานะ PKB/RAG และฐานข้อมูล |
| GET | /api/rooms | รายการห้องสนทนา |
| POST | /api/rooms | สร้างห้อง; body { "name": "...", "topic": "..." } |
| GET | /api/evidence | ระบบหลักฐาน 5 ส่วนและ records |
| POST | /api/evidence | บันทึกหลักฐาน; body { "content", "source", "credibility" } |
RAG
| Method | Path | คำอธิบาย |
|---|---|---|
| POST | /api/rag/ingest | บันทึกเอกสารพร้อม embedding |
| POST | /api/rag/search | ค้นหาเอกสารที่คล้ายคำถามมากที่สุด |
Helping Components และ Docs
| Method | Path | คำอธิบาย |
|---|---|---|
| POST | /api/shrink | ย่อเนื้อหาตามจำนวนประโยค |
| POST | /api/helping/{task} | shrink, refine, code_check, docs_polish, gitignore_gen, eslint_scan |
| POST | /api/eslint | ตรวจโค้ด JavaScript ในรูปแบบ inline |
| GET | `/api/gitignore?stack=node | python |
| GET | /api/docs-fix | เทียบฟีเจอร์/endpoint เก่าและใหม่ |
| GET | /api/docs | Swagger UI |
| GET | /api/redoc | ReDoc |
ตัวอย่างเรียก C0 gate (ไม่ส่ง header จะได้ 401):
curl.exe -sS [http://127.0.0.1:8123/api/c0](http://127.0.0.1:8123/api/c0) -H "X-C0-Gate: local-dev-key"

ตรวจสอบสถานะฐานข้อมูล
GET /api/db/status ในโหมด memory fallback:
{
  "mode": "memory-fallback",
  "reason": "postgres unavailable: connection timeout expired",
  "vector_dim": 256,
  "counts": { "rooms": 2, "evidence": 0, "documents": 0 }
}

เมื่อเชื่อม Postgres/pgvector สำเร็จค่าคาดหวัง:
{
  "mode": "postgres-pgvector",
  "reason": "connected",
  "counts": { "rooms": 2, "evidence": 0, "documents": 0 }
}

Governance, CI/CD และ Health Contract
 * Health Check Standard: GET /api/health ต้องคืน 200, status: "ok", sha และ Cache-Control: no-store เพื่อใช้ตรวจ SHA parity และกัน edge cache ค้างหลัง deploy
 * Workflows:
   * ci.yml — ตรวจ ruff, pyright, pytest, pnpm/turbo, repo guards และ PR checklist
   * docs-validate.yml — ตรวจเอกสารใน PR และมี scheduled job แยกสำหรับ audit ลิงก์ทั้ง repo
   * sync-after-merge.yml — sync หลัง merge บน main, deploy และรัน post-deploy smoke test
   * pr-status-report.yml — สรุปสถานะ OPEN PR (แยก Draft กับ Ready-for-Review)
 * เอกสารกำกับดูแล: ดู CONTRIBUTING.md, SECURITY.md, CHANGELOG.md และ .github/CODEOWNERS
หมายเหตุการพัฒนา
 * ข้อมูลใน memory fallback ไม่คงอยู่หลังหยุดเซิร์ฟเวอร์; ใช้ฐานข้อมูลจริงสำหรับการใช้งานต่อเนื่อง
 * โค้ดเดิมของ repo มีส่วนของ Next.js, static pages, เอกสาร Obsidian และตัวอย่าง helper อื่นๆ ที่ยังไม่ถูกรวมเข้ากับ backend นี้
 * รายละเอียดการต่อ Supabase และการแก้ปัญหา Docker engine อยู่ใน BACKEND_SETUP.md
 * ดู SECURITY.md และ CONTRIBUTING.md ก่อนส่งการเปลี่ยนแปลงกลับเข้า repo
License
อ้างอิงจากไฟล์ LICENSE ในโปรเจกต์

### ข้อควรระวังก่อน commit
* ถ้า `docs-validate.yml` มีการ fail relative link ให้ตรวจว่ามีไฟล์ `BACKEND_SETUP.md`, `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, และ `LICENSE` อยู่จริงในตำแหน่งที่อ้างถึง
* ตรวจว่า `src/main.py` ส่ง `sha` และ `Cache-Control: no-store` ตรงกับคำอธิบายใน `README.md` จริง ๆ



