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

function main() {
  const inputPath = path.resolve(process.cwd(), 'quiz_questions.json');
  const outputPath = path.resolve(process.cwd(), 'quiz_log.md');

  const raw = fs.readFileSync(inputPath, 'utf8');
  const questions = JSON.parse(raw);

  if (!Array.isArray(questions) || questions.length === 0) {
    throw new Error('quiz_questions.json must be a non-empty array');
  }

  const selected = shuffle(questions).slice(0, 5);

  const answers = selected.map((q) => {
    const options = Array.isArray(q.options) ? q.options : [];
    const chosen = options[0] ?? '';
    const isCorrect = chosen === q.answer;

    return {
      question: q.question ?? '',
      chosen,
      correct: q.answer ?? '',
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
  console.log(`Quiz log updated (${answers.length} questions)!`);
}

main();
