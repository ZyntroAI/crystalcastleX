import assert from "node:assert/strict";
import test from "node:test";

function filterClients(clients, query) {
  const q = String(query ?? "").trim().toLowerCase();
  if (!q) return clients;
  return clients.filter((c) =>
    [c.name, c.company, c.email].some((v) => String(v ?? "").toLowerCase().includes(q))
  );
}

function normalizeImportedClients(raw) {
  if (!Array.isArray(raw)) return [];
  const seen = new Set();
  const out = [];
  for (const item of raw) {
    const name = String(item?.name ?? "").trim();
    const email = String(item?.email ?? "").trim().toLowerCase();
    if (!name) continue;
    const key = email || name.toLowerCase();
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({
      id: typeof item?.id === "string" && item.id ? item.id : `cli-${out.length + 1}`,
      name,
      company: String(item?.company ?? "").trim(),
      email,
    });
  }
  return out;
}

test("filterClients matches name, company, or email case-insensitively", () => {
  const list = [
    { id: "1", name: "Somchai", company: "Siam Tech", email: "somchai@siam.th" },
    { id: "2", name: "Jane", company: "Acme", email: "jane@acme.io" },
  ];
  assert.equal(filterClients(list, "siam").length, 1);
  assert.equal(filterClients(list, "JANE@ACME").length, 1);
  assert.equal(filterClients(list, "missing").length, 0);
});

test("normalizeImportedClients deduplicates and drops empty names", () => {
  const raw = [
    { name: "  ", email: "empty@test.com" },
    { name: "Alpha", email: "ALPHA@test.com" },
    { name: "Alpha Copy", email: "alpha@test.com" },
  ];
  const normalized = normalizeImportedClients(raw);
  assert.equal(normalized.length, 1);
  assert.equal(normalized[0].name, "Alpha");
});
