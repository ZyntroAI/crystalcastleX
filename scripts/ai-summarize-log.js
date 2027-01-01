import fs from "node:fs";
import path from "node:path";

const LOG_DIR = process.env.LOG_DIR || "logs";
const OUT_DIR = process.env.OUT_DIR || "update";
const OPENAI_API_KEY = (process.env.OPENAI_API_KEY || "").trim();
const MODEL = process.env.OPENAI_MODEL || process.env.MODEL || "gpt-4o-mini";
const RUN_ID = process.env.CI_WORKFLOW_RUN_ID || "manual";
const CONCLUSION = process.env.CI_WORKFLOW_CONCLUSION || "unknown";

const MAX_FILES = 25;
const MAX_CHARS_PER_FILE = 8_000;
const MAX_TOTAL_CHARS = 45_000;
const ALLOWED_EXTENSIONS = new Set([".log", ".txt", ".md", ".json", ".out", ".err"]);

const REDACTION_RULES = [
  { label: "github_token", regex: /\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}\b/g },
  { label: "openai_key", regex: /\bsk-[A-Za-z0-9_-]{20,}\b/g },
  { label: "bearer_token", regex: /(authorization:\s*bearer\s+)[^\s"']+/gi },
  { label: "db_password", regex: /(postgres(?:ql)?:\/\/[^:\s]+:)[^@\s]+(@)/gi },
  {
    label: "private_key",
    regex: /-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----/g,
  },
];

function redactText(input) {
  let out = String(input ?? "");
  for (const rule of REDACTION_RULES) {
    if (rule.label === "bearer_token") {
      out = out.replace(rule.regex, "$1[REDACTED]");
    } else if (rule.label === "db_password") {
      out = out.replace(rule.regex, "$1[REDACTED]$2");
    } else {
      out = out.replace(rule.regex, `[REDACTED:${rule.label}]`);
    }
  }
  return out;
}

function collectLogFiles(rootDir) {
  if (!fs.existsSync(rootDir)) return [];
  const results = [];
  const stack = [rootDir];

  while (stack.length > 0 && results.length < MAX_FILES) {
    const current = stack.pop();
    const entries = fs.readdirSync(current, { withFileTypes: true });
    for (const entry of entries) {
      const fullPath = path.join(current, entry.name);
      if (entry.isDirectory()) {
        stack.push(fullPath);
      } else if (entry.isFile()) {
        const ext = path.extname(entry.name).toLowerCase();
        if (ALLOWED_EXTENSIONS.has(ext) || !ext) {
          results.push(fullPath);
          if (results.length >= MAX_FILES) break;
        }
      }
    }
  }

  return results.sort();
}

function buildLogBundle(logDir) {
  const files = collectLogFiles(logDir);
  if (files.length === 0) {
    return { files: [], bundle: "", errorCount: 0, warningCount: 0 };
  }

  let totalChars = 0;
  let errorCount = 0;
  let warningCount = 0;
  const sections = [];

  for (const filePath of files) {
    if (totalChars >= MAX_TOTAL_CHARS) break;
    const raw = fs.readFileSync(filePath, "utf8");
    const redacted = redactText(raw);

    errorCount += (redacted.match(/\b(error|failed|exception|traceback|::error::)\b/gi) || []).length;
    warningCount += (redacted.match(/\b(warn|warning|deprecated|::warning::)\b/gi) || []).length;

    const remaining = MAX_TOTAL_CHARS - totalChars;
    const sliceLimit = Math.min(MAX_CHARS_PER_FILE, remaining);
    const snippet = redacted.slice(-sliceLimit);
    totalChars += snippet.length;

    const rel = path.relative(logDir, filePath);
    sections.push(`### File: ${rel}\n\`\`\`text\n${snippet}\n\`\`\``);
  }

  return {
    files: files.map((f) => path.relative(logDir, f)),
    bundle: sections.join("\n\n"),
    errorCount,
    warningCount,
  };
}

async function summarizeWithOpenAI(prompt) {
  const res = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: {
      Authorization: `Bearer ${OPENAI_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: MODEL,
      temperature: 0.2,
      messages: [
        {
          role: "system",
          content:
            "You are a CI/CD log analyst. Summarize logs concisely in Thai Markdown with sections: Summary, Root Causes, Action Items.",
        },
        { role: "user", content: prompt },
      ],
    }),
    signal: AbortSignal.timeout(60_000),
  });

  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new Error(`OpenAI HTTP ${res.status}: ${body.slice(0, 400)}`);
  }

  const data = await res.json();
  const content = data?.choices?.[0]?.message?.content?.trim();
  if (!content) {
    throw new Error("OpenAI returned an empty summary");
  }
  return content;
}

function buildFallbackSummary(meta, stats) {
  return [
    "### Summary",
    `- CI Run ID: \`${meta.runId}\` (Conclusion: \`${meta.conclusion}\`)`,
    `- Files inspected: **${stats.files.length}** | Error markers: **${stats.errorCount}** | Warning markers: **${stats.warningCount}**`,
    "",
    "### Root Causes",
    "- Fallback heuristic summary generated (no AI response or no log artifacts present).",
    "",
    "### Action Items",
    "- Inspect uploaded CI artifacts directly if the run failed.",
  ].join("\n");
}

async function main() {
  fs.mkdirSync(OUT_DIR, { recursive: true });

  const stats = buildLogBundle(LOG_DIR);
  let bodyMarkdown = "";
  let mode = "heuristic-fallback";

  if (!stats.bundle) {
    bodyMarkdown = buildFallbackSummary({ runId: RUN_ID, conclusion: CONCLUSION }, stats);
  } else if (OPENAI_API_KEY) {
    const prompt = [
      `Workflow Run ID: ${RUN_ID}`,
      `Conclusion: ${CONCLUSION}`,
      `Files (${stats.files.length}): ${stats.files.join(", ")}`,
      `Heuristic counts: errors=${stats.errorCount}, warnings=${stats.warningCount}`,
      "",
      stats.bundle,
    ].join("\n");

    try {
      bodyMarkdown = await summarizeWithOpenAI(prompt);
      mode = `openai:${MODEL}`;
    } catch (err) {
      console.warn(`::warning::AI log summary failed, falling back: ${err.message}`);
      bodyMarkdown = buildFallbackSummary({ runId: RUN_ID, conclusion: CONCLUSION }, stats);
    }
  } else {
    bodyMarkdown = buildFallbackSummary({ runId: RUN_ID, conclusion: CONCLUSION }, stats);
  }

  const markdown = [
    `- Run ID: \`${RUN_ID}\``,
    `- Conclusion: \`${CONCLUSION}\``,
    `- Mode: \`${mode}\``,
    `- Files scanned: \`${stats.files.length}\``,
    "",
    bodyMarkdown,
    "",
  ].join("\n");

  const summaryPath = path.join(OUT_DIR, "SUMMARY.md");
  const jsonPath = path.join(OUT_DIR, "summary.json");

  fs.writeFileSync(summaryPath, markdown, "utf8");
  fs.writeFileSync(
    jsonPath,
    JSON.stringify(
      {
        runId: RUN_ID,
        conclusion: CONCLUSION,
        mode,
        files: stats.files,
        errorCount: stats.errorCount,
        warningCount: stats.warningCount,
        generatedAt: new Date().toISOString(),
      },
      null,
      2
    ) + "\n",
    "utf8"
  );

  console.log(`Wrote ${summaryPath} and ${jsonPath} (${mode})`);
}

main().catch((err) => {
  console.error(`::error::${err.message}`);
  process.exit(1);
});
