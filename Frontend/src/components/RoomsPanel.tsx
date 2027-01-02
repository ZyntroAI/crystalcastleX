"use client";

import { useEffect, useState, type FormEvent } from "react";
import { api, type Room } from "@/lib/api";

export function RoomsPanel() {
  const [rooms, setRooms] = useState<Room[]>([]);
  const [backend, setBackend] = useState<string>("");
  const [name, setName] = useState("");
  const [topic, setTopic] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const load = async () => {
    try {
      const res = await api.listRooms();
      setRooms(res.rooms ?? []);
      setBackend(res.backend);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load rooms");
    }
  };

  useEffect(() => {
    load();
  }, []);

  const onSubmit = async (e: FormEvent) => {
    e.preventDefault();
    if (!name.trim()) return;
    setBusy(true);
    setError(null);

    try {
      await api.createRoom({
        name: name.trim(),
        topic: topic.trim() || undefined,
      });
      setName("");
      setTopic("");
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create room");
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="space-y-4 rounded-lg border border-zinc-800 bg-zinc-950 p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-semibold text-zinc-100">Rooms</h2>
        {backend && (
          <span className="text-xs text-zinc-400">
            backend: {backend} · count: {rooms.length}
          </span>
        )}
      </div>

      <form onSubmit={onSubmit} className="grid gap-3 md:grid-cols-3">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Room name (1-60 chars)"
          maxLength={60}
          className="rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
          required
        />
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Topic (optional)"
          className="rounded border border-zinc-800 bg-zinc-900 px-3 py-2 text-sm text-zinc-100"
        />
        <button
          type="submit"
          disabled={busy}
          className="rounded bg-zinc-100 px-4 py-2 text-sm font-medium text-zinc-900 disabled:opacity-50"
        >
          {busy ? "Creating..." : "Create Room"}
        </button>
      </form>

      {error && (
        <p className="rounded border border-red-500/40 bg-red-500/10 p-2.5 text-xs text-red-300">
          {error}
        </p>
      )}

      <ul className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
        {rooms.map((room, idx) => (
          <li
            key={String(room.id ?? `${room.name}-${idx}`)}
            className="rounded border border-zinc-800 bg-zinc-900/70 p-3 text-xs"
          >
            <p className="font-semibold text-zinc-100">{room.name}</p>
            {room.topic && (
              <p className="mt-1 text-zinc-400">{room.topic}</p>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
