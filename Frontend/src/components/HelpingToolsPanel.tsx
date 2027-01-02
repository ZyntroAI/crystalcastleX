"use client";

import { useState, type FormEvent } from "react";
import { api } from "@/lib/api";

type ToolTab = "shrink" | "eslint" | "gitignore";

export function HelpingToolsPanel() {
  const [tab, setTab] = useState<ToolTab>("shrink");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [output, setOutput] = useState<string>("");

  // Shrink state
  const [text, setText] = useState("");
  const [maxSentences, setMaxSentences] = useState(3);
  const [mode, setMode] = useState<"extract" | "truncate">("extract");

  // ESLint inline state
  const [code, setCode] = useState("const x = 1;\nconsole.log(x);\n");

  // Gitignore state
  const [stack, setStack] = useState<"node" | "python" | "both">("node");

  const runShrink = async (e: FormEvent) => {
    e.preventDefault();
    if (!text.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const res = await api.shrink({
        text: text.trim(),
        max_sentences: maxSentences,
        mode,
      });
      setOutput(JSON.stringify(res, null, 2));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Shrink failed");
    } finally {
      setBusy(false);
    }
  };

  const runEslint = async (e: FormEvent) => {
    e.preventDefault();
    if (!code.trim()) return;
    setBusy(true);
    setError(null);
    try {
      const res = await api.eslintScan(code);
      setOutput(JSON.stringify(res, null, 2));
    } catch (err) {
      setError(err instanceof Error ? err.message : "ESLint scan failed");
    } finally {
      setBusy(false);
    }
  };

  const runGitignore = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const res = await api.gitignore(stack);
      setOutput(res.content);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Gitignore failed");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="space-y-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-zinc-100">Helping Tools</h2>
        <div className="flex gap-1.5" role="tablist" aria-label="Helping tools">
          {(
            [
              ["shrink", "Shrink"],
              ["eslint", "ESLint Scan"],
              ["gitignore", ".gitignore Gen"],
            ] as const
          ).map(([key, label]) => (
            <button
              key={key}
              type="button"
              role="tab"
              aria-selected={tab === key}
              onClick={() => {
                setTab(key);
                setError(null);
              }}
              className={`rounded px-3 py-1 text-xs font-medium ${
                tab === key
                  ? "bg-zinc-100 text-zinc-900"
                  : "border border-zinc-800 bg-zinc-900 text-zinc-300"
              }`}
            >
              {label}
            </button>
          ))}
        </div>
      </div>

      {tab === "shrink" && (
        <form onSubmit={runShrink} className="space-y-3">
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder="Paste text to summarize/condense..."
            rows={4}
            className="w-full rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
            required
          />
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={mode}
              onChange={(e) =>
                setMode(e.target.value as "extract" | "truncate")
              }
              aria-label="shrink mode"
              className="rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-100"
            >
              <option value="extract">extract</option>
              <option value="truncate">truncate</option>
            </select>
            <input
              type="number"
              min={1}
              max={20}
              value={maxSentences}
              onChange={(e) => setMaxSentences(Number(e.target.value) || 3)}
              aria-label="max sentences"
              className="w-24 rounded border border-zinc-800 bg-zinc-900 px-2 py-2 text-xs text-zinc-100"
            />
            <button
              type="submit"
              disabled={busy}
              className="rounded bg-zinc-100 px-4 py-2 text-xs font-medium text-zinc-900 disabled:opacity-50"
            >
              {busy ? "Running..." : "Shrink"}
            </button>
          </div>
        </form>
      )}

      {tab === "eslint" && (
        <form onSubmit={runEslint} className="space-y-3">
          <textarea
            value={code}
            onChange={(e) => setCode(e.target.value)}
            rows={5}
            className="w-full rounded border border-zinc-800 bg-zinc-900 px-3 py-2 font-mono text-xs text-zinc-100"
            required
          />
          <button
            type="submit"
            disabled={busy}
            className="rounded bg-zinc-100 px-4 py-2 text-xs font-medium text-zinc-900 disabled:opacity-50"
          >
            {busy ? "Scanning..." : "Run ESLint Scan"}
          </button>
        </form>
      )}

      {tab === "gitignore" && (
        <form onSubmit={runGitignore} className="flex flex-wrap gap-2">
          <select
            value={stack}
            onChange={(e) =>
              setStack(e.target.value as "node" | "python" | "both")
            }
            aria-label="gitignore stack"
            className="rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-xs text-zinc-100"
          >
            <option value="node">node</option>
            <option value="python">python</option>
            <option value="both">both</option>
          </select>
          <button
            type="submit"
            disabled={busy}
            className="rounded bg-zinc-100 px-4 py-2 text-xs font-medium text-zinc-900 disabled:opacity-50"
          >
            {busy ? "Generating..." : "Generate .gitignore"}
          </button>
        </form>
      )}

      {error && (
        <p className="rounded border border-red-500/40 bg-red-500/10 p-2.5 text-xs text-red-300">
          {error}
        </p>
      )}

      {output && (
        <pre className="max-h-72 overflow-auto rounded border border-zinc-800 bg-zinc-900/70 p-3 font-mono text-[11px] text-zinc-200">
          {output}
        </pre>
      )}
    </section>
  );
}
