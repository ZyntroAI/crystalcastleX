// supabase-client.js — Client-side Supabase helper
// ✅ Load from environment variables (create .env.local file)
const SUPABASE_URL = process.env.NEXT_PUBLIC_SUPABASE_URL
const SUPABASE_ANON_KEY = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY

if (!SUPABASE_URL || !SUPABASE_ANON_KEY) {
  throw new Error('Missing Supabase environment variables: NEXT_PUBLIC_SUPABASE_URL or NEXT_PUBLIC_SUPABASE_ANON_KEY')
}

import { createClient } from '@supabase/supabase-js'

export const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
  auth: {
    persistSession: true,
    autoRefreshToken: true,
    detectSessionInUrl: true,
  },
})

/**
 * Sanitize filename to prevent path traversal attacks
 */
function sanitizeFilename(name) {
  return name.replace(/[^a-zA-Z0-9_.-]/g, '_').replace(/\.\./g, '')
}

/**
 * Upload a file to Supabase Storage
 * @param {File} file - File object to upload
 * @param {string} [customFilename] - Optional custom filename (without extension)
 * @param {string} [bucket='videos'] - Storage bucket name
 * @returns {Promise<string>} Public URL of the uploaded file
 */
export async function uploadImageToStorage(file, customFilename, bucket = 'videos') {
  if (!file) throw new Error('File is required')
  
  const fileExt = file.name.split('.').pop().toLowerCase()
  const safeFilename = sanitizeFilename(customFilename || file.name.replace(/\.[^/.]+$/, ''))
  const fileName = customFilename 
    ? `${safeFilename}.${fileExt}`
    : `uploads/${Date.now()}-${safeFilename}.${fileExt}`

  const { error: uploadError } = await supabase.storage
    .from(bucket)
    .upload(fileName, file, {
      cacheControl: '3600',
      upsert: false,
      contentType: file.type,
    })

  if (uploadError) {
    console.error('[Supabase Upload Error]', uploadError)
    throw new Error(`Upload failed: ${uploadError.message}`)
  }

  const { data, error: urlError } = await supabase.storage
    .from(bucket)
    .getPublicUrl(fileName)

  if (urlError) {
    console.error('[Supabase Public URL Error]', urlError)
    throw new Error(`Failed to get public URL: ${urlError.message}`)
  }

  return data.publicUrl
}

/**
 * Fetch logs from groq_logs table
 * @param {number} [limit=20] - Maximum number of records to fetch
 * @returns {Promise<Array>}
 */
export async function fetchLogs(limit = 20) {
  if (limit < 1 || limit > 1000) throw new Error('Limit must be between 1 and 1000')

  const { data, error } = await supabase
    .from('groq_logs')
    .select('*')
    .order('created_at', { ascending: false })
    .limit(limit)

  if (error) {
    console.error('[Supabase fetchLogs Error]', error)
    throw new Error(`Failed to fetch logs: ${error.message}`)
  }

  return data || []
}

/**
 * Fetch artifacts from artifacts table
 * @param {number} [limit=50] - Maximum number of records to fetch
 * @returns {Promise<Array>}
 */
export async function fetchArtifacts(limit = 50) {
  if (limit < 1 || limit > 1000) throw new Error('Limit must be between 1 and 1000')

  const { data, error } = await supabase
    .from('artifacts')
    .select('*')
    .order('created_at', { ascending: false })
    .limit(limit)

  if (error) {
    console.error('[Supabase fetchArtifacts Error]', error)
    throw new Error(`Failed to fetch artifacts: ${error.message}`)
  }

  return data || []
}
