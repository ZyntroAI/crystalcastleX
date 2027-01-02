Quiz Module — README
A configurable quiz module supporting multiple question types, scoring, and optional progress persistence.
Features
 * Multiple-choice, multi-select, true/false, and short-answer questions
 * Local progress persistence (localStorage) with optional server API sync
 * Timer, progress bar, and immediate answer feedback
 * JSON question import and export
 * Keyboard navigation and ARIA accessibility support
Quick Start
Prerequisites: Node.js 18+ and npm or yarn.
git clone <repository-url>
cd <project-dir>/Quiz

npm install
# or
yarn

npm run dev
# or
yarn dev

Build
npm run build
# or
yarn build

Scripts
 * dev: run the development server
 * build: create a production build
 * test: run unit tests
 * lint: run linters
 * format: format files with Prettier
(Verify that package.json defines these scripts before running.)
Configuration
Store quiz content in src/data/questions.json using the schema below. Optional API settings can be configured via environment variables:
API_BASE_URL=https://api.example.com

Example Question Schema (questions.json)
[
  {
    "id": "q1",
    "type": "multiple-choice",
    "prompt": "What color is the sky?",
    "options": ["Blue", "Green", "Red", "Yellow"],
    "correct": [0],
    "timeLimitSeconds": 30,
    "metadata": {
      "difficulty": "easy",
      "tags": ["nature"]
    }
  }
]

Testing
Use Vitest or Jest for unit tests and Playwright for end-to-end smoke tests.
npm test

Linting and Formatting
 * ESLint with shared project rules
 * Prettier for formatting
 * Pre-commit hooks (such as Husky + lint-staged) for local checks
Deployment
Static or hybrid hosting works well (for example, Vercel, Netlify, or GitHub Pages). Confirm the output directory (dist/ or build/) in your hosting config.
Contributing
 * Fork the repository and create a feature branch.
 * Add or update tests for your changes.
 * Open a pull request with a clear summary and changelog notes for non-trivial changes.
License
Include a LICENSE file (for example, MIT).
Contact
Open an issue in the repository to report bugs or request features.
