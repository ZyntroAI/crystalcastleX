export { default as UploadSection } from './UploadSection.jsx';
export { default as PreviewGrid } from './PreviewGrid.jsx';
export { default as VideoGeneratorPanel } from './VideoGeneratorPanel.jsx';
export { default as StatusBanner } from './StatusBanner.jsx';

export const VIDEO_ENGINES = [
  { value: 'fal', label: '🚀 FAL Kling — คุณภาพระดับมืออาชีพ' },
  { value: 'openai', label: '✨ OpenAI Sora — วิดีโอสมจริง ความยาวสูงสุด 60 วินาที' },
  { value: 'runway', label: '🎬 Runway Gen-2 — ควบคุมการเคลื่อนไหวละเอียด' },
  { value: 'pika', label: '🎨 Pika Labs — อนิเมชันสวย' },
  { value: 'magic', label: '✨ Magic Hour — ฟรี 400 เครดิต/วัน' },
];

export const UPLOAD_LIMITS = {
  maxFiles: 10,
  maxFileSizeBytes: 6 * 1024 * 1024,
  acceptedMimeTypes: ['image/png', 'image/jpeg', 'image/webp'],
};

export const STORAGE_KEYS = {
  filenames: 'filenames',
  promptHistory: 'promptHistory',
  promptDraft: 'promptDraft',
  lastCategory: 'lastCategory',
  lastBrand: 'lastBrand',
};
