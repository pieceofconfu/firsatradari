import { useEffect, useState } from 'react';

const SESSION_KEY = 'firsatradari_visitor_sid';
const HEARTBEAT_MS = 40_000;

/** Ziyaretçi sayısını en az 1 olacak şekilde normalize eder. */
export function normalizeOnlineCount(value: unknown): number {
  if (typeof value !== 'number' || !Number.isFinite(value)) return 1;
  return Math.max(1, Math.floor(value));
}

/** Header rozeti için samimi Türkçe canlı ziyaretçi etiketi üretir. */
export function formatLiveVisitorsLabel(count: number): string {
  const safe = normalizeOnlineCount(count);
  return `${safe.toLocaleString('tr-TR')} genç gezgin!`;
}

function getOrCreateSessionId(): string {
  if (typeof window === 'undefined') return 'ssr-session';
  try {
    const existing = window.sessionStorage.getItem(SESSION_KEY);
    if (existing && existing.length >= 8) return existing;
    const generated =
      typeof crypto !== 'undefined' && typeof crypto.randomUUID === 'function'
        ? crypto.randomUUID()
        : `v-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    window.sessionStorage.setItem(SESSION_KEY, generated);
    return generated;
  } catch {
    return `v-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
  }
}

/**
 * Cloudflare Worker /api/presence uç noktasıyla gerçek zamanlı aktif ziyaretçi
 * sayısını takip eder (yerel geliştirmede veya çevrimdışında güvenle 1 döner).
 */
export function useLiveVisitors(): number {
  const [onlineCount, setOnlineCount] = useState<number>(1);

  useEffect(() => {
    let active = true;
    const sessionId = getOrCreateSessionId();

    const ping = async () => {
      if (typeof document !== 'undefined' && document.visibilityState === 'hidden') {
        return;
      }
      try {
        const res = await fetch('./api/presence', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id: sessionId }),
          cache: 'no-store',
        });
        if (!res.ok) return;
        const payload = (await res.json()) as { online?: number };
        if (active) {
          setOnlineCount(normalizeOnlineCount(payload.online));
        }
      } catch {
        // Ağ veya yerel dev ortamında sessizce mevcut sayıyı koru
      }
    };

    const handleVisibility = () => {
      if (document.visibilityState === 'visible') {
        void ping();
      }
    };

    const handleLeave = () => {
      try {
        if (typeof navigator !== 'undefined' && typeof navigator.sendBeacon === 'function') {
          const blob = new Blob([JSON.stringify({ id: sessionId })], {
            type: 'application/json',
          });
          navigator.sendBeacon('./api/presence/leave', blob);
        }
      } catch {
        // Çıkışta hata olursa yoksay
      }
    };

    void ping();
    const timer = window.setInterval(() => {
      void ping();
    }, HEARTBEAT_MS);

    document.addEventListener('visibilitychange', handleVisibility);
    window.addEventListener('pagehide', handleLeave);

    return () => {
      active = false;
      window.clearInterval(timer);
      document.removeEventListener('visibilitychange', handleVisibility);
      window.removeEventListener('pagehide', handleLeave);
    };
  }, []);

  return onlineCount;
}
