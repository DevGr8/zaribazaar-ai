export const ALLOWED_CATEGORIES = [
  'Product Damage',
  'Material Quality',
  'Colour Mismatch',
  'Stitching & Finishing',
  'Delivery Delay',
  'Wrong Item',
  'Positive Feedback',
  'Unclear Complaint',
]

export const ALLOWED_ARTISAN_GROUPS = [
  'Blue Pottery',
  'Block Print Textiles',
  'Zari Embroidery',
  'Wooden Handicrafts',
  'Brass & Metalwork',
  'Unknown',
]

function getActiveRole() {
  try {
    const saved = sessionStorage.getItem('zb_user')
    return saved ? JSON.parse(saved)?.role || 'Operations Lead' : 'Operations Lead'
  } catch {
    return 'Operations Lead'
  }
}

async function request(path, options = {}) {
  const headers = {
    ...(options.headers || {}),
    'X-User-Role': getActiveRole(),
  }
  const res = await fetch(path, { ...options, headers })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  health: () => request('/api/health'),
  getReviews: () => request('/api/reviews'),
  loadSample: () => request('/api/reviews/load-sample', { method: 'POST' }),
  addReview: (payload) =>
    request('/api/reviews/add', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  uploadReviews: (file) => {
    const form = new FormData()
    form.append('file', file)
    return request('/api/reviews/upload', { method: 'POST', body: form })
  },
  runClean: () => request('/api/pipeline/clean', { method: 'POST' }),
  runAnalyze: (confidence_threshold = 0.7) =>
    request('/api/pipeline/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ confidence_threshold }),
    }),
  submitHumanReview: (reviewId, payload) =>
    request(`/api/human-review/${reviewId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  updateReply: (reviewId, payload) =>
    request(`/api/replies/${reviewId}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  getAnalytics: () => request('/api/analytics'),
  getValidation: () => request('/api/validation'),
  getPrompts: () => request('/api/prompts'),
  updatePrompt: (promptId, patch) =>
    request(`/api/prompts/${promptId}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(patch),
    }),
  getExportXlsxUrl: () => `/api/export/xlsx?role=${encodeURIComponent(getActiveRole())}`,
}
