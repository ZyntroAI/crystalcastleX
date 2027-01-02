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
