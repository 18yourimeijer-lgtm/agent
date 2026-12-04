import { useEffect, useState } from 'react';
import { api } from '../api/client';

export function useAnalysis(documentId) {
  const [analysis, setAnalysis] = useState(null);
  const [error, setError] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!documentId) {
      setAnalysis(null);
      return undefined;
    }
    let cancelled = false;
    setLoading(true);
    setError(null);
    api
      .getAnalysis(documentId)
      .then((data) => !cancelled && setAnalysis(data))
      .catch((e) => !cancelled && setError(e.message))
      .finally(() => !cancelled && setLoading(false));
    return () => {
      cancelled = true;
    };
  }, [documentId]);

  return { analysis, error, loading };
}

export function useDocuments(pollDocumentId) {
  const [documents, setDocuments] = useState([]);
  const [health, setHealth] = useState(null);

  useEffect(() => {
    let timer;
    const load = async () => {
      try {
        const [docs, h] = await Promise.all([api.listDocuments(), api.health()]);
        setDocuments(docs);
        setHealth(h);
      } catch {
        /* backend mogelijk nog niet opgestart */
      }
      timer = setTimeout(load, 2500);
    };
    load();
    return () => clearTimeout(timer);
  }, [pollDocumentId]);

  return { documents, health };
}
