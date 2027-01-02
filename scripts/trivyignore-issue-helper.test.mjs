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
