import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { manageTrivyIgnoreIssue } from "./trivyignore-issue-helper.mjs";

const MARKER = "<!-- trivyignore-expiry-alert -->";
const REPO_CONTEXT = { owner: "ZyntroAI", repo: "crystalcastleX" };

function createMockGitHub(initialIssues = []) {
  const issues = structuredClone(initialIssues);
  const calls = {
    created: [],
    updated: [],
    commented: [],
    listParams: [],
  };

  const listForRepo = async (params) => {
    calls.listParams.push(params);
    return { data: issues };
  };

  const github = {
    paginate: async (fn, params) => {
      const res = await fn(params);
      return res.data.filter((item) => item.state === (params.state || "open"));
    },
    rest: {
      issues: {
        listForRepo,
        create: async (params) => {
          const nextNumber = issues.length + 1;
          const record = { number: nextNumber, state: "open", ...params };
          issues.push(record);
          calls.created.push(params);
          return { data: record };
        },
        update: async (params) => {
          const target = issues.find((i) => i.number === params.issue_number);
          if (target) {
            Object.assign(target, params);
          }
          calls.updated.push(params);
          return { data: target };
        },
        createComment: async (params) => {
          calls.commented.push(params);
          return { data: { id: calls.commented.length } };
        },
      },
    },
  };

  return { github, issues, calls };
}

describe("manageTrivyIgnoreIssue", () => {
  it("creates a new issue in sync mode when none exists", async () => {
    const { github, calls } = createMockGitHub([
      { number: 1, state: "open", title: "PR", pull_request: {}, body: MARKER },
    ]);

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: "::error::.trivyignore:1: EXPIRED",
      exitCode: "1",
      runNumber: 42,
      runUrl: "https://github.com/ZyntroAI/crystalcastleX/actions/runs/42",
    });

    assert.deepEqual(result, { action: "created", issueNumber: 2 });
    assert.equal(calls.created.length, 1);
    assert.equal(calls.updated.length, 0);
    assert.match(calls.created[0].body, /EXPIRED \/ INVALID/);
    assert.match(calls.created[0].body, /\[Run #42\]/);
    assert.deepEqual(calls.created[0].labels, ["security", "maintenance"]);
  });

  it("updates an existing issue in sync mode and uses EXPIRING SOON for exitCode 0", async () => {
    const { github, calls } = createMockGitHub([
      {
        number: 10,
        state: "open",
        title: "Old title",
        body: `${MARKER}\nold report`,
      },
    ]);

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: "::warning::expiring in 5d",
      exitCode: "0",
      runNumber: 43,
    });

    assert.deepEqual(result, { action: "updated", issueNumber: 10 });
    assert.equal(calls.created.length, 0);
    assert.equal(calls.updated.length, 1);
    assert.equal(calls.updated[0].issue_number, 10);
    assert.match(calls.updated[0].body, /EXPIRING SOON/);
    assert.match(calls.updated[0].body, /Run #43/);
  });

  it("comments and closes an open issue in close mode", async () => {
    const { github, calls, issues } = createMockGitHub([
      {
        number: 7,
        state: "open",
        title: "Alert",
        body: `${MARKER}\nexpired`,
      },
    ]);

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "close",
      runNumber: 44,
      runUrl: "https://github.com/ZyntroAI/crystalcastleX/actions/runs/44",
    });

    assert.deepEqual(result, { action: "closed", issueNumber: 7 });
    assert.equal(calls.commented.length, 1);
    assert.match(calls.commented[0].body, /Resolved automatically/);
    assert.equal(calls.updated.length, 1);
    assert.equal(calls.updated[0].state, "closed");
    assert.equal(calls.updated[0].state_reason, "completed");
    assert.equal(issues[0].state, "closed");
  });

  it("returns noop in close mode when no matching open issue exists", async () => {
    const { github, calls } = createMockGitHub([
      { number: 8, state: "closed", body: MARKER },
    ]);

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "close",
      runNumber: 45,
    });

    assert.deepEqual(result, { action: "noop", issueNumber: null });
    assert.equal(calls.commented.length, 0);
    assert.equal(calls.updated.length, 0);
  });

  it("throws on unsupported mode", async () => {
    const { github } = createMockGitHub();

    await assert.rejects(
      () =>
        manageTrivyIgnoreIssue({
          github,
          repoContext: REPO_CONTEXT,
          mode: "invalid",
        }),
      /Unsupported mode: invalid/
    );
  });
});

  it("finds and updates an existing issue across multiple paginated pages", async () => {
    const pages = [
      [
        { number: 1, state: "open", title: "Other issue", body: "unrelated" },
        { number: 2, state: "open", title: "Open PR", pull_request: {}, body: MARKER },
      ],
      [
        { number: 99, state: "open", title: "Page 2 alert", body: `${MARKER}\nold page 2` },
      ],
    ];

    let paginateCalls = 0;
    const updated = [];
    const created = [];

    const github = {
      paginate: async (fn, params) => {
        paginateCalls++;
        await fn(params);
        return pages.flat().filter((item) => item.state === (params.state || "open"));
      },
      rest: {
        issues: {
          listForRepo: async () => ({ data: [] }),
          create: async (params) => {
            created.push(params);
            return { data: { number: 100 } };
          },
          update: async (params) => {
            updated.push(params);
            return { data: params };
          },
          createComment: async () => ({ data: {} }),
        },
      },
    };

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: "\n  ::warning::expiring in 2d  \n",
      exitCode: "0",
      runNumber: 51,
    });

    assert.equal(paginateCalls, 1);
    assert.deepEqual(result, { action: "updated", issueNumber: 99 });
    assert.equal(created.length, 0);
    assert.equal(updated.length, 1);
    assert.equal(updated[0].issue_number, 99);
    assert.match(updated[0].body, /```text\n::warning::expiring in 2d\n```/);
  });

  it("trims whitespace and preserves fenced report block for oversized payloads", async () => {
    const { github, calls } = createMockGitHub();
    const oversizedReport = `\n\n${"::error::CVE-2026-99999 expired\n".repeat(400)}   \n`;

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: oversizedReport,
      exitCode: "1",
      runNumber: 52,
    });

    assert.deepEqual(result, { action: "created", issueNumber: 1 });
    assert.equal(calls.created.length, 1);

    const body = calls.created[0].body;
    assert.ok(body.startsWith(MARKER));
    assert.ok(!body.includes("```text\n\n"));
    assert.ok(!body.includes("   \n```"));
    assert.match(body, /```text\n::error::CVE-2026-99999 expired[\s\S]+\n```/);
  });
/**
 * Shared helper for managing the .trivyignore expiry alert GitHub Issue.
 *
 * @param {object} params
 * @param {import('@octokit/rest').Octokit} params.github
 * @param {{ owner: string, repo: string }} params.repoContext
 * @param {'sync' | 'close'} params.mode
 * @param {string} [params.marker]
 * @param {string} [params.title]
 * @param {string} [params.report]
 * @param {number} [params.maxReportChars]
 * @param {string} [params.exitCode]
 * @param {string[]} [params.labels]
 * @param {string} [params.runUrl]
 * @param {number | string} [params.runNumber]
 */
export async function manageTrivyIgnoreIssue({
  github,
  repoContext,
  mode,
  marker = "<!-- trivyignore-expiry-alert -->",
  title = "Security: .trivyignore entries expiring or expired",
  report = "",
  maxReportChars = 4000,
  exitCode = "0",
  labels = ["security", "maintenance"],
  runUrl = "",
  runNumber = "",
}) {
  const { owner, repo } = repoContext;

  const openIssues = await github.paginate(github.rest.issues.listForRepo, {
    owner,
    repo,
    state: "open",
    per_page: 100,
  });

  const existing = openIssues.find(
    (issue) => !issue.pull_request && (issue.body || "").includes(marker)
  );

  if (mode === "close") {
    if (!existing) {
      console.log("No open .trivyignore expiry alert issue to close.");
      return { action: "noop", issueNumber: null };
    }

    const runRef = runUrl ? `[Run #${runNumber}](${runUrl})` : `Run #${runNumber}`;
    await github.rest.issues.createComment({
      owner,
      repo,
      issue_number: existing.number,
      body: [
        "Resolved automatically: no expired or expiring `.trivyignore` entries remain.",
        `Verified in ${runRef}.`,
      ].join("\n"),
    });

    await github.rest.issues.update({
      owner,
      repo,
      issue_number: existing.number,
      state: "closed",
      state_reason: "completed",
    });

    console.log(`Closed issue #${existing.number}`);
    return { action: "closed", issueNumber: existing.number };
  }

  if (mode !== "sync") {
    throw new Error(`Unsupported mode: ${mode}`);
  }

  const limit =
    typeof maxReportChars === "number" && Number.isFinite(maxReportChars) && maxReportChars > 0
      ? Math.floor(maxReportChars)
      : 4000;

  const trimmedReport = String(report || "").trim();
  const isTruncated = trimmedReport.length > limit;
  const boundedReport = isTruncated
    ? `${trimmedReport.slice(0, limit).trimEnd()}\n... [truncated ${trimmedReport.length - limit} chars]`
    : trimmedReport;

  const statusLabel = String(exitCode) !== "0" ? "EXPIRED / INVALID" : "EXPIRING SOON";
  const runRef = runUrl ? `[Run #${runNumber}](${runUrl})` : `Run #${runNumber}`;

  const body = [
    marker,
    `## ${statusLabel} — \`.trivyignore\` Expiry Report`,
    "",
    `Checked on workflow run: ${runRef}`,
    "",
    "```text",
    boundedReport,
    "```",
    ...(isTruncated
      ? ["", `> Note: Report exceeded ${limit} characters and was truncated.`]
      : []),
    "",
    "### Action Required",
    "- Upgrade affected dependencies (`pnpm` / `pip`) or fix misconfigurations.",
    "- Remove expired entries or extend `exp:YYYY-MM-DD` with a documented rationale.",
  ].join("\n");

  if (existing) {
    await github.rest.issues.update({
      owner,
      repo,
      issue_number: existing.number,
      title,
      body,
    });
    console.log(`Updated existing issue #${existing.number}`);
    return { action: "updated", issueNumber: existing.number };
  }

  const created = await github.rest.issues.create({
    owner,
    repo,
    title,
    body,
    labels,
  });
  console.log(`Created issue #${created.data.number}`);
  return { action: "created", issueNumber: created.data.number };
}

  it("truncates oversized reports at maxReportChars and appends truncation note", async () => {
    const { github, calls } = createMockGitHub();
    const line = "::error::CVE-2026-99999 expired\n";
    const oversizedReport = `\n  ${line.repeat(200)}  `;
    const maxReportChars = 250;

    const result = await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: oversizedReport,
      maxReportChars,
      exitCode: "1",
      runNumber: 53,
    });

    assert.deepEqual(result, { action: "created", issueNumber: 1 });
    assert.equal(calls.created.length, 1);

    const body = calls.created[0].body;
    const match = body.match(/```text\n([\s\S]*?)\n```/);
    assert.ok(match, "fenced report block should exist");

    const fencedContent = match[1];
    assert.ok(fencedContent.includes("... [truncated "));
    assert.ok(fencedContent.length <= maxReportChars + 80);
    assert.match(body, new RegExp(`Note: Report exceeded ${maxReportChars} characters`));
  });

  it("falls back to default maxReportChars when given non-positive or invalid values", async () => {
    const { github, calls } = createMockGitHub();
    const oversizedReport = "x".repeat(4500);

    await manageTrivyIgnoreIssue({
      github,
      repoContext: REPO_CONTEXT,
      mode: "sync",
      report: oversizedReport,
      maxReportChars: 0,
      exitCode: "0",
      runNumber: 54,
    });

    const body = calls.created[0].body;
    assert.match(body, /Note: Report exceeded 4000 characters/);
  });
