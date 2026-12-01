# CrystalCastleX Backend — FastAPI + Postgres/pgvector + Supabase (วิธีต่อจริง)

แอปนี้สร้างขึ้นเพื่อเติมส่วนที่ repo ดั้งเดิมไม่มี: FastAPI backend จริงตาม endpoint ใน README
ชั้นฐานข้อมูลรองรับ 3 ระดับ (เลือกอัตโนมัติ):

1. **Supabase Cloud** — ตั้ง `SUPABASE_URL` + `SUPABASE_SERVICE_ROLE_KEY` (REST adapter, `src/db_supabase.py`)
2. **Postgres + pgvector จริง** — ตั้ง `DATABASE_URL` (psycopg 3 + extension `vector`); ใช้ได้ทั้ง container ในเครื่องและ Supabase pooler URL
3. **Memory fallback** — ถ้าไม่มีฐานข้อมูลใดติดต่อได้, API ยังทำงานครบแต่ข้อมูลอยู่ในหน่วยความจำ

## ไฟล์ในชุดนี้

| ไฟล์ | หน้าที่ |
| --- | --- |
| `src/main.py` | FastAPI app, lifespan `init_db()`, ทุก endpoint |
| `main.py` | shim `uvicorn main:app` ตรงกับ `CMD` ใน Dockerfile |
| `src/db.py` | resolution 3 ระดับ, schema DDL, CRUD rooms/evidence, ingest/search RAG |
| `src/db_supabase.py` | adapter แบบ optional สำหรับ Supabase REST API |
| `db/schema.sql` | schema จริง: `rooms`, `evidence`, `documents(vector(256))`, HNSW index, `match_documents()` |
| `requirements.txt` | fastapi, uvicorn[standard], python-dotenv, pydantic, psycopg[binary] |
| `requirements.optional.txt` | supabase, openai, pgvector, tiktoken (ติดตั้งเมื่อมีคีย์) |
| `scripts/start_pg.ps1` | สร้าง container `crystal-pg` จาก `pgvector/pgvector:pg16` อัตโนมัติ |
| `scripts/probe_api.ps1` | ทดสอบทุก endpoint รวม DB status และ RAG ingest/search |
| `.env` | ค่า default; มีตัวอย่าง `DATABASE_URL` แสดงความคิดเห็นไว้ |

## รันบนเครื่องนี้ (Windows)

พอร์ต 8000 ถูก OS block บนเครื่องนี้ (`WinError 10013`) จึงทดสอบที่ 8123; โค้ด default ยังคง 8000 สำหรับ container/Linux:

```powershell
cd crystalcastleX
.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8123
# Swagger : http://127.0.0.1:8123/api/docs
# ReDoc    : http://127.0.0.1:8123/api/redoc
# Health   : http://127.0.0.1:8123/api/health
# DB status: http://127.0.0.1:8123/api/db/status
```

ทดสอบอัตโนมัติ:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\probe_api.ps1 -Base http://127.0.0.1:8123
```

## ก. Postgres + pgvector ในเครื่อง (แนะนำก่อน)

ต้องมี Docker Desktop พร้อม engine แล้วรัน:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\start_pg.ps1
```

สคริปต์จะ: เปิด Docker Desktop → รอ engine → pull `pgvector/pgvector:pg16` → สร้าง container `crystal-pg`
ด้วย `POSTGRES_USER=crystal`, `POSTGRES_PASSWORD=crystalpass`, `POSTGRES_DB=crystalcastle`, map `5432:5432`
backend จะสร้างตาราง/index/function เองตอน startup (`init_db()` รัน DDL จาก `db/schema.sql`)

`GET /api/db/status` ควรเปลี่ยนเป็น:

```json
{ "mode": "postgres-pgvector", "reason": "connected", "counts": { "rooms": 2, "evidence": 0, "documents": 0 } }
```

หมายเหตุ: ถ้า Docker Desktop เปิดครั้งแรก ต้องกดยอมรับข้อกำหนด/ติดตั้ง WSL2 ใน GUI หน้าจอก่อน; สคริปต์จะรอ engine ไม่เกิน ~8 นาทีแล้วเขียน `ENGINE_TIMEOUT` ลง `.logs\docker-pg.log`

## ข. Supabase Cloud (เติมทีหลัง)

วิธีที่ 1 — ใช้ Postgres pooler โดยตรง (แนะนำ, ใช้ RAG/pgvector code path เดียวกัน):

1. Supabase project → SQL editor รัน `db/schema.sql` (รวม `CREATE EXTENSION IF NOT EXISTS vector;`)
2. Settings → Database → Connection string (URI) แบบ transaction/ session pooler
3. วางใน `.env`:

```
DATABASE_URL=postgresql://postgres.<ref>:<password>@aws-0-<region>.pooler.supabase.com:5432/postgres
```

รันเซิร์ฟเวอร์ใหม่; `/api/db/status` เป็น `postgres-pgvector` ทันที (ฝั่ง cloud)

วิธีที่ 2 — REST adapter:

```
SUPABASE_URL=https://<project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service_role key>
pip install -r requirements.optional.txt
```

`src/db_supabase.py` จะใช้งานเมื่อทั้งสองคีย์ครบ; `/api/auth/status` และ `/api/pkb` จะแสดง `supabase_configured: true`

## RAG ingest / search

```
POST /api/rag/ingest   { "title": "...", "content": "...", "source": "docs/README.md" }
POST /api/rag/search   { "query": "...", "top_k": 3 }
```

- embedding engine ปัจจุบัน: `local-hash-256` (deterministic, ไม่ต้องใช้ API)
- เมื่อเติม `OPENAI_API_KEY` และติดตั้ง `requirements.optional.txt` สามารถสลับเป็น OpenAI embeddings ได้โดยแก้ฟังก์ชัน `embed()` ใน `src/db.py` (interface ingest/search เดิมไม่เปลี่ยน)
- บน Postgres จริงการค้นหาใช้ `match_documents()` (HNSW cosine, score = `1 - <=>`)

## Endpoint ที่เพิ่มรอบนี้

`GET /api/db/status` · `POST /api/rag/ingest` · `POST /api/rag/search`
(เดิม: `/api/health`, `/api/c0`, `/api/version`, `/api/feat`, `/api/rooms`, `/api/evidence`, `/api/pkb`, `/api/auth/status`, `/api/gitignore`, `/api/docs-fix`, `/api/docs`, `/api/redoc`, `/api/openapi.json`, `/api/shrink`, `/api/helping/{task}`, `/api/eslint`)
