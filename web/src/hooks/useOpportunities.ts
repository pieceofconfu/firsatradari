import { useEffect, useState } from 'react';
import type { OpportunitiesPayload } from '../types/opportunity';

interface UseOpportunitiesResult {
  data: OpportunitiesPayload | null;
  loading: boolean;
  error: string | null;
}

export function useOpportunities(): UseOpportunitiesResult {
  const [data, setData] = useState<OpportunitiesPayload | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;

    async function load() {
      try {
        const response = await fetch('./data/opportunities.json', { cache: 'no-cache' });
        if (!response.ok) {
          throw new Error(`Veri yüklenemedi (HTTP ${response.status})`);
        }
        const payload: OpportunitiesPayload = await response.json();
        if (active) {
          setData(payload);
          setError(null);
        }
      } catch (err) {
        if (active) {
          const message =
            err instanceof Error
              ? err.message
              : 'Fırsat listesi yüklenirken beklenmeyen bir hata oluştu.';
          setError(message);
        }
      } finally {
        if (active) setLoading(false);
      }
    }

    load();
    return () => {
      active = false;
    };
  }, []);

  return { data, loading, error };
}
