// smoke.test.ts
import { loginUser, uploadImage, generateVideoWithFal, viewGallery } from '../lib/services';
import mockData from './fixtures/mockData';

describe('AI Video Smoke Flow', () => {
  it('should complete end-to-end AI video generation flow', async () => {
    // 1. User Login
    const user = await loginUser({ username: 'testUser', password: 'securePass' });
    expect(user).toHaveProperty('token');

    // 2. Upload Image
    const uploadResult = await uploadImage(user.token, mockData.imageFile);
    expect(uploadResult).toHaveProperty('imageUrl');

    // 3. Generate AI Video
    const videoResult = await generateVideoWithFal({
      token: user.token,
      imageUrl: uploadResult.imageUrl,
      prompt: 'fashion style showcase'
    });
    expect(videoResult).toHaveProperty('videoUrl');
    expect(videoResult.caption).toMatch(/fashion|style|trend/i);

    // 4. View Gallery
    const gallery = await viewGallery(user.token);
    expect(gallery).toEqual(
      expect.arrayContaining([
        expect.objectContaining({ videoUrl: videoResult.videoUrl })
      ])
    );
  });
});

import { describe, expect, it } from "vitest";

const BASE_URL = (process.env.SMOKE_BASE_URL ?? "http://127.0.0.1:3000").replace(/\/$/, "");
const EXPECTED_SHA = process.env.EXPECTED_SHA ?? "";

interface HealthPayload {
  status?: string;
  ok?: boolean;
  sha?: string;
}

describe("Production / Preview Smoke Test", () => {
  it("returns HTTP 200 on / with no-cache request", async () => {
    const res = await fetch(`${BASE_URL}/`, {
      cache: "no-store",
      headers: { "Cache-Control": "no-cache, no-store" },
    });
    expect(res.status).toBe(200);
  });

  it("returns healthy JSON, no-store cache headers, and matching SHA on /api/health", async () => {
    const res = await fetch(`${BASE_URL}/api/health?cb=${Date.now()}`, {
      cache: "no-store",
      headers: { "Cache-Control": "no-cache, no-store", Pragma: "no-cache" },
    });

    expect(res.status).toBe(200);

    const cacheControl = (res.headers.get("cache-control") ?? "").toLowerCase();
    expect(cacheControl).toContain("no-store");

    const age = Number.parseInt(res.headers.get("age") ?? "0", 10);
    expect(Number.isNaN(age) ? 0 : age).toBeLessThanOrEqual(5);

    const body = (await res.json()) as HealthPayload;
    expect(body.status === "ok" || body.status === "healthy" || body.ok === true).toBe(true);

    if (EXPECTED_SHA && body.sha && body.sha !== "unknown") {
      expect(EXPECTED_SHA.startsWith(body.sha) || body.sha.startsWith(EXPECTED_SHA)).toBe(true);
    }
  });
});
