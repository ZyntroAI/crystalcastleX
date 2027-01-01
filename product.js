const STORAGE_KEYS = Object.freeze({
  artifacts: 'artifacts',
  history: 'studio_history',
});

function readStorageArray(key) {
  try {
    const raw = localStorage.getItem(key);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function writeStorageArray(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch {
    return false;
  }
}

function formatLocalYYYYMMDD(date = new Date()) {
  const year = date.getFullYear().toString();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}${month}${day}`;
}

function sanitizeSegment(value, fallback, maxLen = 30) {
  const cleaned = String(value ?? '')
    .trim()
    .replace(/\s+/g, '-')
    .replace(/[^a-zA-Z0-9_-ก-ฮะ-์]/g, '')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '')
    .slice(0, maxLen);
  return cleaned || fallback;
}

/**
 * Generate a product filename from #categorySelect and #brandInput,
 * display it in #output, and record it in artifacts and studio_history.
 */
function generateProduct() {
  const categoryEl = document.getElementById('categorySelect');
  const brandEl = document.getElementById('brandInput');
  const outputEl = document.getElementById('output');

  const rawCategory = categoryEl?.value ?? 'Product';
  const rawBrand = brandEl?.value ?? 'Brand';

  const category = sanitizeSegment(rawCategory, 'Product', 24);
  const brand = sanitizeSegment(rawBrand, 'Brand', 24);
  const now = new Date();
  const createdAt = now.toISOString();
  const filename = `${formatLocalYYYYMMDD(now)}-${category}-${brand}`;

  if (outputEl) {
    outputEl.textContent = filename;
  }

  saveToLocalStorage(filename, createdAt);
  saveToHistory({
    name: filename,
    category,
    brand,
    createdAt,
  });

  return filename;
}

/**
 * Append an artifact record to the "artifacts" list in localStorage.
 */
function saveToLocalStorage(filename, createdAt = new Date().toISOString()) {
  const safeName = String(filename ?? '').trim();
  if (!safeName) return;

  const artifacts = readStorageArray(STORAGE_KEYS.artifacts);
  artifacts.push({
    name: safeName,
    createdAt,
  });

  writeStorageArray(STORAGE_KEYS.artifacts, artifacts.slice(-500));
}

/**
 * Prepend a new history entry to "studio_history" and keep the latest 50 entries.
 */
function saveToHistory(data) {
  if (!data || typeof data !== 'object') return;

  const entry = {
    name: String(data.name ?? '').trim(),
    category: data.category ? String(data.category) : undefined,
    brand: data.brand ? String(data.brand) : undefined,
    createdAt: data.createdAt || new Date().toISOString(),
  };
  if (!entry.name) return;

  const history = readStorageArray(STORAGE_KEYS.history);
  history.unshift(entry);
  writeStorageArray(STORAGE_KEYS.history, history.slice(0, 50));
}
