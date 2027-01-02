const fs = require('node:fs');
const path = require('node:path');

function shuffle(items) {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function escapeCell(value) {
  return String(value ?? '')
    .replace(/\|/g, '\\|')
    .replace(/\r?\n+/g, ' ')
    .trim();
}

function parseArgs(argv) {
  const args = { count: 5, input: null, output: null };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === '--input' && argv[i + 1]) {
      args.input = argv[++i];
    } else if (arg === '--output' && argv[i + 1]) {
      args.output = argv[++i];
    } else if (arg === '--count' && argv[i + 1]) {
      const parsed = Number.parseInt(argv[++i], 10);
      if (Number.isFinite(parsed) && parsed > 0) args.count = parsed;
    }
  }
  return args;
}

function resolveInputPath(explicitInput) {
  if (explicitInput) return path.resolve(process.cwd(), explicitInput);
  const candidates = [
    path.resolve(process.cwd(), 'questions.json'),
    path.resolve(process.cwd(), 'quiz_questions.json'),
    path.resolve(__dirname, 'questions.json'),
    path.resolve(__dirname, 'quiz_questions.json'),
  ];
  const found = candidates.find((candidate) => fs.existsSync(candidate));
  return found ?? candidates[0];
}

function resolveExpectedAnswer(q, options) {
  if (typeof q.answer === 'string') return q.answer;
  if (Array.isArray(q.correct) && typeof q.correct[0] === 'number') {
    return options[q.correct[0]] ?? '';
  }
  return '';
}

function main() {
  const { count, input, output } = parseArgs(process.argv.slice(2));
  const inputPath = resolveInputPath(input);
  const outputPath = output
    ? path.resolve(process.cwd(), output)
    : path.resolve(path.dirname(inputPath), 'quiz_log.md');

  const raw = fs.readFileSync(inputPath, 'utf8');
  const questions = JSON.parse(raw);

  if (!Array.isArray(questions) || questions.length === 0) {
    throw new Error(`${path.basename(inputPath)} must be a non-empty array`);
  }

  const selected = shuffle(questions).slice(0, Math.min(count, questions.length));

  const answers = selected.map((q) => {
    const options = Array.isArray(q.options) ? q.options : [];
    const chosen = options[0] ?? '';
    const expected = resolveExpectedAnswer(q, options);
    const isCorrect = expected !== '' && chosen === expected;

    return {
      question: q.prompt ?? q.question ?? '',
      chosen,
      correct: expected,
      result: isCorrect ? '✅' : '❌',
    };
  });

  const date = new Date().toISOString().split('T')[0];
  const lines = [
    `# Quiz Log - ${date}`,
    '',
    '| ข้อ | คำถาม | คำตอบที่เลือก | คำตอบที่ถูกต้อง | ผลลัพธ์ |',
    '|-----|--------|---------------|------------------|----------|',
  ];

  answers.forEach((a, i) => {
    lines.push(
      `| ${i + 1} | ${escapeCell(a.question)} | ${escapeCell(a.chosen)} | ${escapeCell(a.correct)} | ${a.result} |`
    );
  });

  fs.writeFileSync(outputPath, `${lines.join('\n')}\n`, 'utf8');
  console.log(`Quiz log updated (${answers.length} questions) -> ${path.basename(outputPath)}`);
}

main();
