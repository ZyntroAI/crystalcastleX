รวมทั้ง 3 ก้อน (api.ts, HealthBadge, RagWorkbench, EvidencePanel, RoomsPanel) เข้า Frontend/src/app/page.tsx พร้อมเช็กลิสต์ตรวจ lint, typecheck และ build ครับ
1. Frontend/src/app/page.tsx
import { HealthBadge } from "@/components/HealthBadge";
import { RagWorkbench } from "@/components/RagWorkbench";
import { EvidencePanel } from "@/components/EvidencePanel";
import { RoomsPanel } from "@/components/RoomsPanel";

export default function HomePage() {
  const isMock = process.env.NEXT_PUBLIC_USE_MOCK === "true";

  return (
    <main className="mx-auto max-w-6xl space-y-6 px-4 py-8 text-zinc-100">
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-zinc-800 pb-4">
        <div>
          <h1 className="text-xl font-semibold tracking-tight">
            CrystalCastleX Control Console
          </h1>
          <p className="text-xs text-zinc-400">
            RAG Workbench · Evidence 5-Part System · Multi-Room API
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {isMock && (
            <span className="rounded border border-amber-500/40 bg-amber-500/10 px-2.5 py-1 text-xs text-amber-300">
              MOCK MODE
            </span>
          )}
          <HealthBadge />
        </div>
      </header>

      <RagWorkbench />
      <EvidencePanel />
      <RoomsPanel />
    </main>
  );
}

2. ตรวจ lint, typecheck และ build (รันในโฟลเดอร์ Frontend/)
# 1. TypeScript strict check
npx tsc --noEmit

# 2. ESLint (ตรวจโค้ดและ security rules)
npm run lint

# 3. Production build
npm run build

3. เช็กลิสต์ก่อนขึ้น PR / Deploy
 * Alias @/: ตรวจว่า tsconfig.json มี "@/*": ["./src/*"] (หรือปรับ import path ให้ตรงโครงสร้างจริง)
 * Backend pairing: เปิด FastAPI ที่ [http://127.0.0.1:8123](http://127.0.0.1:8123) (หรือตั้ง NEXT_PUBLIC_API_BASE ให้ชี้ไปที่ host/proxy ที่ถูกต้อง) แล้วลอง ingest/search, add evidence และ create room
 * Security: ยืนยันว่าไม่มี NEXT_PUBLIC_C0_GATE_TOKEN หรือ secret ใดๆ ใน .env / bundle
ถ้าอยากเพิ่ม Helping Tools Panel (shrink / eslint / gitignore) หรือทำ Next.js route proxy สำหรับ /api/c0 ต่อ แจ้งได้เลยครับ


import { ConsoleShell } from "@/components/ConsoleShell";

export const dynamic = "force-dynamic";

export default function HomePage() {
  const isMock = process.env.NEXT_PUBLIC_USE_MOCK === "true";

  return <ConsoleShell isMock={isMock} />;
}

