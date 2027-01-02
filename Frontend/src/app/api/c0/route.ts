import { NextResponse } from "next/server";

const API_BASE = (
  process.env.API_BASE_URL ??
  process.env.NEXT_PUBLIC_API_BASE ??
  "http://127.0.0.1:8123"
).replace(/\/+$/, "");

export async function GET(request: Request) {
  const incomingToken = request.headers.get("x-c0-gate");
  const serverToken =
    incomingToken ||
    process.env.C0_GATE_TOKEN ||
    process.env.X_API_KEY;

  if (!serverToken) {
    return NextResponse.json(
      { error: "C0 gate token is not configured on server" },
      { status: 401 }
    );
  }

  try {
    const upstream = await fetch(`${API_BASE}/api/c0`, {
      method: "GET",
      headers: {
        "X-C0-Gate": serverToken,
      },
      cache: "no-store",
    });

    const text = await upstream.text();
    return new NextResponse(text, {
      status: upstream.status,
      headers: {
        "Content-Type":
          upstream.headers.get("content-type") ?? "application/json",
        "Cache-Control": "no-store",
      },
    });
  } catch (err) {
    return NextResponse.json(
      {
        error: "Failed to reach backend C0 gate",
        detail: err instanceof Error ? err.message : "unknown error",
      },
      { status: 502 }
    );
  }
}
