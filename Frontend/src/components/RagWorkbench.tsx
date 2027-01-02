"use client";

import { useState, type FormEvent } from "react";
import { api, type RagSearchResult } from "@/lib/api";

export function RagWorkbench() {
  const [title, setTitle] = useState("");
  const [source, setSource] = useState("docs/note.md");
  const [content, setContent] = useState("");
  const [ingestMessage, setIngestMessage] = useState<string | null>(null);

  const [query, setQuery] = useState("");
  const [topK, setTopK] = useState(5);
  const [meta, setMeta] = useState<{ engine: string; backend: string } | null>(
    null
  );
  const [results, setResults] = useState<RagSearchResult[]>([]);
  const [busy, setBusy] = useState<"ingest" | "search" | null>(null);
  const [error, setError] = useState<string | null>(null);

  const onIngest = async (e: FormEvent) => {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    setBusy("ingest");
    setError(null);
    setIngestMessage(null);

    try {
      await api.ragIngest({
        title: title.trim(),
        source: source.trim() || undefined,
        content: content.trim(),
      });
      setIngestMessage(`Ingested: "${title.trim()}"`);
      setTitle("");
      setContent("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Ingest failed");
    } finally {
      setBusy(null);
    }
  };

  const onSearch = async (e: FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setBusy("search");
    setError(null);

    try {
      const res = await api.ragSearch({ query: query.trim(), top_k: topK });
      setMeta({ engine: res.engine, backend: res.backend });
      setResults(res.results ?? []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Search failed");
    } finally {
      setBusy(null);
    }
  };

  return (
    <section className="grid gap-6 md:grid-cols-2">
      <form
        onSubmit={onIngest}
        className="space-y-3 rounded-lg border border-zinc-800 bg-zinc-950 p-4"
      >
        <h2 className="text-sm font-semibold text-zinc-100">RAG Ingest</h2>
        <input
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Document title"
          className="w-full rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
          required
        />
        <input
          value={source}
          onChange={(e) => setSource(e.target.value)}
          placeholder="Source path (e.g. docs/README.md)"
          className="w-full rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
        />
        <textarea
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="Content to embed & index..."
          rows={5}
          className="w-full rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
          required
        />
        <button
          type="submit"
          disabled={busy !== null}
          className="rounded bg-zinc-100 px-4 py-2 text-sm font-medium text-zinc-900 disabled:opacity-50"
        >
          {busy === "ingest" ? "Ingesting..." : "Ingest Document"}
        </button>
        {ingestMessage && (
          <p className="text-xs text-emerald-400">{ingestMessage}</p>
        )}
      </form>

      <div className="space-y-3 rounded-lg border border-zinc-800 bg-zinc-950 p-4">
        <form onSubmit={onSearch} className="space-y-3">
          <h2 className="text-sm font-semibold text-zinc-100">RAG Search</h2>
          <div className="flex gap-2">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search query..."
              className="flex-1 rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
              required
            />
            <input
              type="number"
              min={1}
              max={20}
              value={topK}
              onChange={(e) => setTopK(Number(e.target.value) || 5)}
              className="w-20 rounded border border-zinc-800 bg-zinc-900 px-2 py-2 text-sm text-zinc-100"
              aria-label="top_k"
            />
          </div>
          <button
            type="submit"
            disabled={busy !== null}
            className="rounded border border-zinc-700 bg-zinc-900 px-4 py-2 text-sm font-medium text-zinc-100 disabled:opacity-50"
          >
            {busy === "search" ? "Searching..." : "Search"}
          </button>
        </form>

        {meta && (
          <p className="text-xs text-zinc-400">
            engine: <span className="text-zinc-200">{meta.engine}</span> ·
            backend: <span className="text-zinc-200">{meta.backend}</span>
          </p>
        )}

        <ul className="space-y-2">
          {results.map((item, idx) => (
            <li
              key={`${item.source ?? "doc"}-${idx}`}
              className="rounded border border-zinc-800 bg-zinc-900/70 p-3 text-xs"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-zinc-100">
                  {item.title ?? `Result #${idx + 1}`}
                </span>
                {typeof item.score === "number" && (
                  <span className="text-zinc-400">
                    score {item.score.toFixed(3)}
                  </span>
                )}
              </div>
              {item.source && (
                <p className="mt-0.5 text-zinc-500">{item.source}</p>
              )}
              {item.content && (
                <p className="mt-1.5 line-clamp-3 text-zinc-300">
                  {item.content}
                </p>
              )}
            </li>
          ))}
        </ul>
      </div>

      {error && (
        <p className="md:col-span-2 rounded border border-red-500/40 bg-red-500/10 p-3 text-xs text-red-300">
          {error}
        </p>
      )}
    </section>
  );
}
