import assert from "node:assert/strict";
import test from "node:test";

function buildContentBrief({ topic, platform, cta }) {
  const cleanTopic = String(topic ?? "").trim();
  if (!cleanTopic) throw new Error("Topic is required");

  return {
    platform: platform || "linkedin",
    hook: `${cleanTopic} — what actually breaks in production`,
    cta: cta || "Save this checklist for your next release.",
    hasDisclosure: true,
  };
}

test("buildContentBrief produces required fields and disclosure flag", () => {
  const brief = buildContentBrief({
    topic: "Turborepo remote cache",
    platform: "x",
  });
  assert.equal(brief.platform, "x");
  assert.equal(brief.hasDisclosure, true);
  assert.ok(brief.hook.includes("Turborepo remote cache"));
});
