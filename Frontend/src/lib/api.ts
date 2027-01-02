export interface HealthResponse {
  status: string;
  app: string;
  version: string;
  sha?: string;
  timestamp: string;
  environment: string;
  checks: {
    api: string;
    c0_gate: string;
    database: string;
    vector: string;
    supabase_cloud_configured: boolean;
    rag: string;
  };
}

export interface Room {
  id?: string | number;
  name: string;
  topic?: string | null;
}

export interface EvidencePart {
  key: string;
  name: string;
  purpose: string;
}

export interface EvidenceResponse {
  parts: EvidencePart[];
  record_count: number;
  records: Array<Record<string, unknown>>;
  backend: string;
}

export interface RagSearchResult {
  title?: string;
  content?: string;
  source?: string | null;
  score?: number;
}

export class ApiError extends Error {
  readonly status: number;
  readonly path: string;
  readonly body: string;

  constructor(status: number, path: string, body: string, statusText: string) {
    super(`API ${status} on ${path}: ${body || statusText}`);
    this.name = "ApiError";
    this.status = status;
    this.path = path;
    this.body = body;
  }
}

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE ?? "http://127.0.0.1:8123"
).replace(/\/+$/, "");

async function request<T>(
  path: string,
  init?: RequestInit & { timeoutMs?: number }
): Promise<T> {
  const { timeoutMs = 10_000, headers, ...rest } = init ?? {};
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);

  const mergedHeaders = new Headers(headers);
  if (rest.body != null && !mergedHeaders.has("Content-Type")) {
    mergedHeaders.set("Content-Type", "application/json");
  }

  try {
    const res = await fetch(`${API_BASE}${path}`, {
      ...rest,
      signal: rest.signal ?? controller.signal,
      headers: mergedHeaders,
      cache: "no-store",
    });

    if (!res.ok) {
      const body = await res.text().catch(() => "");
      throw new ApiError(res.status, path, body, res.statusText);
    }
    return (await res.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

export const api = {
  health: () => request<HealthResponse>("/api/health"),
  dbStatus: () => request<Record<string, unknown>>("/api/db/status"),
  pkbStatus: () => request<Record<string, unknown>>("/api/pkb"),

  listRooms: () =>
    request<{ count: number; rooms: Room[]; backend: string }>("/api/rooms"),
  createRoom: (payload: { name: string; topic?: string }) =>
    request<Room>("/api/rooms", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listEvidence: () => request<EvidenceResponse>("/api/evidence"),
  addEvidence: (payload: {
    content: string;
    source: string;
    credibility: number;
  }) =>
    request<Record<string, unknown>>("/api/evidence", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  ragIngest: (payload: {
    title: string;
    content: string;
    source?: string;
    metadata?: Record<string, unknown>;
  }) =>
    request<Record<string, unknown>>("/api/rag/ingest", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  ragSearch: (payload: { query: string; top_k?: number }) =>
    request<{
      query: string;
      engine: string;
      backend: string;
      count: number;
      results: RagSearchResult[];
    }>("/api/rag/search", {
      method: "POST",
      body: JSON.stringify({ query: payload.query, top_k: payload.top_k ?? 5 }),
    }),

  shrink: (payload: {
    text: string;
    max_sentences?: number;
    mode?: "extract" | "truncate";
  }) =>
    request<Record<string, unknown>>("/api/shrink", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  eslintScan: (code: string) =>
    request<Record<string, unknown>>("/api/eslint", {
      method: "POST",
      body: JSON.stringify({ code }),
    }),

  gitignore: (stack: "node" | "python" | "both" = "node") =>
    request<{ filename: string; stack: string; content: string }>(
      `/api/gitignore?stack=${stack}`
    ),

  // เรียกตรงเฉพาะกรณีฝั่ง server/proxy หรือ token ที่ผู้ใช้กรอกเอง
  c0Gate: (gateToken: string) =>
    request<Record<string, unknown>>("/api/c0", {
      headers: { "X-C0-Gate": gateToken },
    }),

  // เรียกผ่าน Next.js Route Handler (/api/c0) เพื่อเก็บ secret ไว้ฝั่ง server
  c0GateProxy: async (gateToken?: string) => {
    const res = await fetch("/api/c0", {
      headers: gateToken ? { "X-C0-Gate": gateToken } : undefined,
      cache: "no-store",
    });
    if (!res.ok) {
      const body = await res.text().catch(() => "");
      throw new ApiError(res.status, "/api/c0", body, res.statusText);
    }
    return (await res.json()) as Record<string, unknown>;
  },
};
