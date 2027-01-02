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

  const statusLabel = String(exitCode) !== "0" ? "EXPIRED / INVALID" : "EXPIRING SOON";
  const runRef = runUrl ? `[Run #${runNumber}](${runUrl})` : `Run #${runNumber}`;

  const body = [
    marker,
    `## ${statusLabel} — \`.trivyignore\` Expiry Report`,
    "",
    `Checked on workflow run: ${runRef}`,
    "",
    "```text",
    String(report || "").trim(),
    "```",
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
