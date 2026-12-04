const BASE = '/api';

async function request(path, options = {}) {
  const resp = await fetch(`${BASE}${path}`, options);
  if (!resp.ok) {
    let detail = `${resp.status} ${resp.statusText}`;
    try {
      const data = await resp.json();
      detail = data.detail || detail;
    } catch {
      /* ignore */
    }
    throw new Error(detail);
  }
  return resp.json();
}

export const api = {
  health: () => request('/health'),
  upload: (files) => {
    const form = new FormData();
    files.forEach((f) => form.append('files', f));
    return request('/documents', { method: 'POST', body: form });
  },
  listDocuments: () => request('/documents'),
  getDocument: (id) => request(`/documents/${id}`),
  deleteDocument: (id) => request(`/documents/${id}`, { method: 'DELETE' }),
  reprocess: (id) => request(`/documents/${id}/reprocess`, { method: 'POST' }),
  getAnalysis: (id) => request(`/analyses/${id}`),
  exportUrl: (id, kind) => `${BASE}/export/${id}/${kind}`,
};
