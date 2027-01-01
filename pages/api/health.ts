import type { NextApiRequest, NextApiResponse } from "next";

function resolveSha(): string {
  return (
    process.env.VERCEL_GIT_COMMIT_SHA ??
    process.env.NEXT_PUBLIC_GIT_SHA ??
    process.env.GITHUB_SHA ??
    "unknown"
  );
}

export default function handler(req: NextApiRequest, res: NextApiResponse): void {
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.setHeader("Allow", "GET, HEAD");
    res.status(405).json({ status: "error", error: "Method Not Allowed" });
    return;
  }

  res.setHeader(
    "Cache-Control",
    "no-store, no-cache, must-revalidate, proxy-revalidate, max-age=0"
  );
  res.setHeader("Pragma", "no-cache");
  res.setHeader("Expires", "0");
  res.setHeader("CDN-Cache-Control", "no-store");
  res.setHeader("Vercel-CDN-Cache-Control", "no-store");

  res.status(200).json({
    status: "ok",
    ok: true,
    service: "pages-api",
    sha: resolveSha(),
    timestamp: new Date().toISOString(),
  });
}
