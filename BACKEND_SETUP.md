File created successfully at: C:\Users\SNAP\Dola\chats\2026-12-01\new-chat-2\crystalcastleX\BACKEND_SETUP.md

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
# DB status: http://127
---
This content is too long to show in full.
