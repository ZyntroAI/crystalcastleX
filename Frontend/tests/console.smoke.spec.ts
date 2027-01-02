import { expect, test, type Page } from "@playwright/test";

async function mockCrystalCastleApis(page: Page) {
  const evidenceRecords: Array<Record<string, unknown>> = [
    { id: 1, content: "Initial verified note", source: "docs/init.md", credibility: 0.9 },
  ];
  const rooms: Array<{ id: number; name: string; topic?: string }> = [
    { id: 1, name: "general", topic: "PKB sync" },
  ];
  const ragDocs: Array<{ title: string; content: string; source: string; score: number }> = [];

  await page.route("**/api/health", async (route) => {
    await route.fulfill({
      status: 200,
      headers: {
        "content-type": "application/json",
        "cache-control": "no-store",
      },
      body: JSON.stringify({
        status: "ok",
        app: "CrystalCastleX",
        version: "2.8.0",
        sha: "deadbeef1234",
        timestamp: "2027-01-02T00:00:00.000Z",
        environment: "test",
        checks: {
          api: "ok",
          c0_gate: "available",
          database: "postgres-pgvector",
          vector: "pgvector dim=1536",
          supabase_cloud_configured: false,
          rag: "online",
        },
      }),
    });
  });

  await page.route("**/api/rag/ingest", async (route) => {
    const body = route.request().postDataJSON() as {
      title: string;
      content: string;
      source?: string;
    };
    ragDocs.unshift({
      title: body.title,
      content: body.content,
      source: body.source ?? "inline",
      score: 0.98,
    });
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ stored: true, title: body.title }),
    });
  });

  await page.route("**/api/rag/search", async (route) => {
    const body = route.request().postDataJSON() as { query: string; top_k?: number };
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        query: body.query,
        engine: "pgvector-test",
        backend: "postgres-pgvector",
        count: ragDocs.length,
        results: ragDocs.slice(0, body.top_k ?? 5),
      }),
    });
  });

  await page.route("**/api/evidence", async (route) => {
    if (route.request().method() === "POST") {
      const body = route.request().postDataJSON() as {
        content: string;
        source: string;
        credibility: number;
      };
      evidenceRecords.unshift({ id: evidenceRecords.length + 1, ...body });
      await route.fulfill({
        status: 201,
        contentType: "application/json",
        body: JSON.stringify(evidenceRecords[0]),
      });
      return;
    }

    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        parts: [
          { key: "source_tracking", name: "Source Tracking", purpose: "track source" },
          { key: "verification_log", name: "Verification Log", purpose: "log checks" },
          { key: "credibility_score", name: "Credibility Score", purpose: "0..1 score" },
          { key: "version_traceability", name: "Version Traceability", purpose: "file version" },
          { key: "citation", name: "Citation", purpose: "citation block" },
        ],
        record_count: evidenceRecords.length,
        records: evidenceRecords,
        backend: "postgres-pgvector",
      }),
    });
  });

  await page.route("**/api/rooms", async (route) => {
    if (route.request().method() === "POST") {
      const body = route.request().postDataJSON() as { name: string; topic?: string };
      const created = { id: rooms.length + 1, name: body.name, topic: body.topic };
      rooms.push(created);
      await route.fulfill({
        status: 201,
        contentType: "application/json",
        body: JSON.stringify(created),
      });
      return;
    }

    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        count: rooms.length,
        rooms,
        backend: "postgres-pgvector",
      }),
    });
  });

  await page.route("**/api/shrink", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ helper: "shrink", condensed: "Short summary.", compression_ratio: 0.4 }),
    });
  });

  await page.route("**/api/eslint", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        file: "inline.js",
        summary: { errors: 0, warnings: 1 },
        findings: [{ line: 2, rule: "no-console", severity: "warning" }],
      }),
    });
  });

  await page.route("**/api/gitignore**", async (route) => {
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        filename: ".gitignore",
        stack: "both",
        content: "node_modules/\n.venv/\n",
      }),
    });
  });
}

test.describe("CrystalCastleX Console smoke tests", () => {
  test("renders HealthBadge, RagWorkbench, EvidencePanel, RoomsPanel, and HelpingToolsPanel", async ({
    page,
  }) => {
    const consoleErrors: string[] = [];
    const pageErrors: string[] = [];

    page.on("console", (msg) => {
      if (msg.type() === "error") consoleErrors.push(msg.text());
    });
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await mockCrystalCastleApis(page);
    await page.goto("/", { waitUntil: "domcontentloaded" });

    // 1. HealthBadge
    await expect(page.getByText("CrystalCastleX")).toBeVisible();
    await expect(page.getByText("DB: postgres-pgvector")).toBeVisible();
    await expect(page.getByText("RAG: online")).toBeVisible();

    // 2. RagWorkbench: ingest -> search
    await page.getByPlaceholder("Document title").fill("Architecture Note");
    await page.getByPlaceholder("Content to embed & index...").fill("pgvector hybrid search setup");
    await page.getByRole("button", { name: "Ingest Document" }).click();
    await expect(page.getByText('Ingested: "Architecture Note"')).toBeVisible();

    await page.getByPlaceholder("Search query...").fill("hybrid search");
    await page.getByRole("button", { name: "Search" }).click();
    await expect(page.getByText("Architecture Note")).toBeVisible();

    // 3. EvidencePanel: 5-part cards + add record
    await expect(page.getByText("Evidence 5-Part System")).toBeVisible();
    await expect(page.getByText("Source Tracking")).toBeVisible();
    await page.getByPlaceholder("Evidence claim / summary").fill("SHA parity verified");
    await page.getByRole("button", { name: "Add" }).click();
    await expect(page.getByText(/SHA parity verified/)).toBeVisible();

    // 4. RoomsPanel: list + create room
    await expect(page.getByText("Rooms")).toBeVisible();
    await page.getByPlaceholder("Room name (1-60 chars)").fill("release-room");
    await page.getByRole("button", { name: "Create Room" }).click();
    await expect(page.getByText("release-room")).toBeVisible();

    // 5. HelpingToolsPanel: shrink -> eslint -> gitignore
    await expect(page.getByRole("heading", { name: "Helping Tools" })).toBeVisible();
    await page.getByPlaceholder("Paste text to summarize/condense...").fill("Long sentence one. Long sentence two.");
    await page.getByRole("button", { name: "Shrink" }).click();
    await expect(page.getByText(/Short summary\./)).toBeVisible();

    await page.getByRole("tab", { name: "ESLint Scan" }).click();
    await page.getByRole("button", { name: "Run ESLint Scan" }).click();
    await expect(page.getByText(/"no-console"/)).toBeVisible();

    await page.getByRole("tab", { name: ".gitignore Gen" }).click();
    await page.getByRole("button", { name: "Generate .gitignore" }).click();
    await expect(page.getByText(/\.venv\//)).toBeVisible();

    expect(pageErrors).toEqual([]);
    expect(consoleErrors).toEqual([]);
  });
});
