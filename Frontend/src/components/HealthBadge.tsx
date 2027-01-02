"use client";

import { useEffect, useState } from "react";
import { api, type HealthResponse } from "@/lib/api";

export function HealthBadge() {
  const [data, setData] = useState<HealthResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    const load = async () => {
      try {
        const res = await api.health();
        if (!active) return;
        setData(res);
        setError(null);
      } catch (err) {
        if (!active) return;
        setError(err instanceof Error ? err.message : "Health check failed");
      }
    };

    load();
    const timer = setInterval(load, 15000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  if (error) {
    return (
      <div className="inline-flex items-center gap-2 rounded-md border border-red-500/40 bg-red-500/10 px-3 py-1.5 text-xs text-red-300">
        <span>API Offline</span>
        <span className="truncate max-w-64">{error}</span>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="inline-flex items-center gap-2 rounded-md border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-xs text-zinc-400">
        Checking API...
      </div>
    );
  }

  const isPg = data.checks.database === "postgres-pgvector";

  return (
    <div className="flex flex-wrap items-center gap-2 rounded-md border border-zinc-800 bg-zinc-900 px-3 py-1.5 text-xs text-zinc-200">
      <span
        className={`h-2 w-2 rounded-full ${
          isPg ? "bg-emerald-400" : "bg-amber-400"
        }`}
      />
      <span className="font-semibold">{data.app}</span>
      <span className="text-zinc-400">v{data.version}</span>
      <span className="rounded bg-zinc-800 px-1.5 py-0.5 text-zinc-300">
        DB: {data.checks.database}
      </span>
      <span className="rounded bg-zinc-800 px-1.5 py-0.5 text-zinc-300">
        RAG: {data.checks.rag}
      </span>
    </div>
  );
}
