"use client";

import { useEffect, useState, type FormEvent } from "react";
import { api, type EvidenceResponse } from "@/lib/api";

export function EvidencePanel() {
  const [data, setData] = useState<EvidenceResponse | null>(null);
  const [content, setContent] = useState("");
  const [source, setSource] = useState("docs/evidence.md");
  const [credibility, setCredibility] = useState(0.8);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      const res = await api.listEvidence();
      setData(res);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load evidence");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!content.trim() || !source.trim()) return;
    setBusy(true);
    setError(null);

    try {
      await api.addEvidence({
        content: content.trim(),
        source: source.trim(),
        credibility: Math.min(1, Math.max(0, credibility)),
      });
      setContent("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to add evidence");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="space-y-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-zinc-100">
          Evidence 5-Part System
        </h2>
        {data && (
          <span className="text-xs text-zinc-400">
            backend: {data.backend} · records: {data.record_count}
          </span>
        )}
      </div>

      {data?.parts && data.parts.length > 0 && (
        <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-5">
          {data.parts.map((part) => (
            <div
              key={part.key}
              className="rounded border border-zinc-800 bg-zinc-900/60 p-2.5 text-xs"
            >
              <p className="font-medium text-zinc-100">{part.name}</p>
              <p className="mt-1 text-zinc-400">{part.purpose}</p>
            </div>
          ))}
        </div>
      )}

      <form onSubmit={onSubmit} className="grid gap-3 md:grid-cols-4">
        <input
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Evidence claim / summary"
          className="md:col-span-2 rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
          required
        />
        <input
          value={source}
          onChange={(e) => setSource(e.target.value)}
          placeholder="Source URL or doc"
          className="rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
          required
        />
        <div className="flex gap-2">
          <input
            type="number"
            step="0.05"
            min={0}
            max={1}
            value={credibility}
            onChange={(e) => setCredibility(Number(e.target.value))}
            aria-label="credibility"
            className="w-24 rounded border border-zinc-800 bg-zinc-900 px-2 py-2 text-sm text-zinc-100"
          />
          <button
            type="submit"
            disabled={busy}
            className="flex-1 rounded bg-zinc-100 px-3 py-2 text-sm font-medium text-zinc-900 disabled:opacity-50"
          >
            {busy ? "Saving..." : "Add"}
          </button>
        </div>
      </form>

      {error && (
        <p className="rounded border border-red-500/40 bg-red-500/10 p-2.5 text-xs text-red-300">
          {error}
        </p>
      )}

      <ul className="space-y-2">
        {(data?.records ?? []).map((rec, idx) => (
          <li
            key={String(rec.id ?? idx)}
            className="rounded border border-zinc-800 bg-zinc-900/70 p-3 text-xs text-zinc-200"
          >
            <pre className="whitespace-pre-wrap break-words font-mono text-[11px] text-zinc-300">
              {JSON.stringify(rec, null, 2)}
            </pre>
          </li>
        ))}
      </ul>
    </section>
  );
}
