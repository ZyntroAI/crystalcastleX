// tests/sync-env.test.js
// CrystalCastle Sync Environment Unit Test Example

// เก็บค่า env เดิมไว้
const originalEnv = { ...process.env };

beforeEach(() => {
  // reset environment ทุกครั้งก่อน test
  process.env = { ...originalEnv };
});

afterEach(() => {
  // cleanup mock/stub ทุกครั้ง
  jest.clearAllMocks();
});

describe('CrystalCastle Sync Environment Tests', () => {
  test('should return consistent env variable', () => {
    process.env.API_KEY = 'test-key';
    expect(process.env.API_KEY).toBe('test-key');
  });

  test('should handle async function consistently', async () => {
    const fetchData = async () => Promise.resolve({ ok: true });
    const result = await fetchData();
    expect(result.ok).toBe(true);
  });

  test('should mock external service consistently', async () => {
    const mockService = jest.fn().mockResolvedValue({ data: [1, 2, 3] });
    const result = await mockService();
    expect(result.data).toEqual([1, 2, 3]);
  });
});

import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import test from "node:test";

const REQUIRED_KEYS = [
  "NEXT_PUBLIC_APP_ENV",
  "VERCEL_ORG_ID",
  "VERCEL_PROJECT_ID",
  "TURBO_TEAM",
];

function parseEnvKeys(content) {
  return content
    .split(/\r?\n/)
    .map((line) => line.trim())
    .filter((line) => line && !line.startsWith("#") && line.includes("="))
    .map((line) => line.split("=", 1)[0].trim());
}

test(".env.example contains required keys without placeholder leaks", () => {
  const examplePath = path.resolve(process.cwd(), ".env.example");
  assert.ok(fs.existsSync(examplePath), ".env.example is missing");

  const content = fs.readFileSync(examplePath, "utf8");
  const keys = new Set(parseEnvKeys(content));

  for (const key of REQUIRED_KEYS) {
    assert.ok(keys.has(key), `Missing required env key in .env.example: ${key}`);
  }

  assert.doesNotMatch(content, /(sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{20,})/);
});
