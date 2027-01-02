"use client";

import { ThemeProvider } from "@/contexts/ThemeContext";
import RoleGrid from "@/components/skills/RoleGrid";
import { HealthBadge } from "@/components/HealthBadge";
import { RagWorkbench } from "@/components/RagWorkbench";
import { EvidencePanel } from "@/components/EvidencePanel";
import { RoomsPanel } from "@/components/RoomsPanel";
import { HelpingToolsPanel } from "@/components/HelpingToolsPanel";

interface ConsoleShellProps {
  isMock: boolean;
}

export function ConsoleShell({ isMock }: ConsoleShellProps) {
  return (
    <ThemeProvider>
      <main className="mx-auto max-w-6xl space-y-6 px-4 py-8 text-zinc-100">
        <header className="flex flex-wrap items-center justify-between gap-4 border-b border-zinc-800 pb-4">
          <div>
            <h1 className="text-xl font-semibold tracking-tight">
              CrystalCastleX Control Console
            </h1>
            <p className="text-xs text-zinc-400">
              RAG Workbench · Evidence 5-Part System · Multi-Room API · Skills Roles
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

        <section className="space-y-2">
          <h2 className="text-sm font-semibold text-zinc-200">Skill Roles</h2>
          <RoleGrid />
        </section>

        <RagWorkbench />
        <EvidencePanel />
        <RoomsPanel />
        <HelpingToolsPanel />
      </main>
    </ThemeProvider>
  );
}
