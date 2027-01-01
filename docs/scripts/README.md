# Docs Scripts

เอกสารชุดนี้รวบรวมสคริปต์ช่วยงานสำหรับหมวด `docs/` (เช่น การสร้าง/อัปเดตภาพประกอบ, ตรวจลิงก์ หรือเตรียมข้อมูลประกอบเอกสาร)

## Prerequisites & Environment
- **Runtime:** Python 3.11+ และ/หรือ Node.js 20+ (ขึ้นอยู่กับสคริปต์ที่เลือกใช้)
- **Environment variables:** คัดลอกจาก `.env.example` เฉพาะตัวแปรที่สคริปต์เรียกใช้ (ห้ามใส่ secret จริงในไฟล์เอกสาร)
- **Dependencies:** ติดตั้งผ่าน `venv` / `uv` หรือ `pnpm` / `npm` ให้ตรงกับ lockfile ของโปรเจกต์

## Scripts Overview
| Script | Purpose | Example Command |
| --- | --- | --- |
| `scripts/<name>.py` | เตรียม/ประมวลผลข้อมูลสำหรับ docs | `python docs/scripts/<name>.py --input ...` |
| `scripts/<name>.sh` | รันชุดคำสั่งตรวจสอบเอกสาร/รูปภาพ | `bash docs/scripts/<name>.sh` |

## How to Run
1. ย้ายไปที่ root ของ repository
2. เปิดใช้งาน environment ที่เตรียมไว้
3. รันคำสั่งแบบ dry-run หรือ `--check` ก่อน หากสคริปต์รองรับ
4. ตรวจผลลัพธ์เทียบกับ `docs/assets/ui/dashboard-ui.png` ก่อน commit

## Expected Output Example
```text
[docs-scripts] loaded config from docs/scripts/
[docs-scripts] verified 1 image reference (dashboard-ui.png)
[docs-scripts] generated report -> .cache/docs-report.json (ignored)
DONE (exit=0)
