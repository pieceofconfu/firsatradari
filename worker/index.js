/**
 * Fırsat Radarı Cloudflare Worker (Workers Static Assets + Canlı Ziyaretçi Durable Object)
 *
 * - /api/presence & /api/presence/leave -> PresenceRoom Durable Object (0 TL, gerçek aktif sekme sayısı)
 * - /data/opportunities.json & /data/social_feed.json -> GitHub canlı veri (3 dk önbellek + statik yedek)
 * - Diğer tüm yollar -> Workers Static Assets (SPA fallback dahil)
 */

import { DurableObject } from 'cloudflare:workers';

const GITHUB_RAW_BASE =
  'https://raw.githubusercontent.com/pieceofconfu/firsatradari/main/public';

const LIVE_DATA_PATHS = new Set([
  '/data/opportunities.json',
  '/data/social_feed.json',
]);

const PRESENCE_TTL_MS = 75_000;

export class PresenceRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.sessions = new Map();
  }

  prune(now) {
    for (const [id, lastSeen] of this.sessions.entries()) {
      if (now - lastSeen > PRESENCE_TTL_MS) {
        this.sessions.delete(id);
      }
    }
  }

  heartbeat(sessionId) {
    const now = Date.now();
    this.prune(now);
    if (typeof sessionId === 'string' && sessionId.length >= 6 && sessionId.length <= 64) {
      this.sessions.set(sessionId, now);
    }
    return { online: Math.max(1, this.sessions.size) };
  }

  leave(sessionId) {
    const now = Date.now();
    if (typeof sessionId === 'string') {
      this.sessions.delete(sessionId);
    }
    this.prune(now);
    return { online: this.sessions.size };
  }

  count() {
    this.prune(Date.now());
    return { online: this.sessions.size };
  }
}

function jsonNoStore(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store, no-cache, must-revalidate',
    },
  });
}

async function readSessionId(request) {
  try {
    const text = await request.text();
    if (!text) return '';
    const parsed = JSON.parse(text);
    return typeof parsed?.id === 'string' ? parsed.id.trim() : '';
  } catch {
    return '';
  }
}

async function handlePresence(url, request, env) {
  if (!env.PRESENCE_ROOM) {
    return jsonNoStore({ online: 1 });
  }
  const stub = env.PRESENCE_ROOM.getByName('global-presence');

  if (request.method === 'GET' && url.pathname === '/api/presence') {
    const result = await stub.count();
    return jsonNoStore(result);
  }

  if (request.method === 'POST' && url.pathname === '/api/presence') {
    const sessionId = await readSessionId(request);
    const result = await stub.heartbeat(sessionId);
    return jsonNoStore(result);
  }

  if (request.method === 'POST' && url.pathname === '/api/presence/leave') {
    const sessionId = await readSessionId(request);
    const result = await stub.leave(sessionId);
    return jsonNoStore(result);
  }

  return jsonNoStore({ error: 'Method not allowed' }, 405);
}

async function fetchLiveJsonOrFallback(pathname, request, env) {
  const upstreamUrl = `${GITHUB_RAW_BASE}${pathname}`;
  try {
    const upstream = await fetch(upstreamUrl, {
      cf: { cacheTtl: 180, cacheEverything: true },
      headers: { Accept: 'application/json' },
    });
    if (!upstream.ok) {
      return env.ASSETS.fetch(request);
    }
    const headers = new Headers();
    headers.set('Content-Type', 'application/json; charset=utf-8');
    headers.set('Cache-Control', 'public, max-age=120, s-maxage=180');
    headers.set('X-FirsatRadari-Source', 'github-live');
    return new Response(upstream.body, { status: 200, headers });
  } catch {
    return env.ASSETS.fetch(request);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (url.pathname === '/api/presence' || url.pathname === '/api/presence/leave') {
      return handlePresence(url, request, env);
    }

    if (request.method === 'GET' && LIVE_DATA_PATHS.has(url.pathname)) {
      return fetchLiveJsonOrFallback(url.pathname, request, env);
    }

    const assetResponse = await env.ASSETS.fetch(request);
    if (assetResponse.status !== 404) {
      return assetResponse;
    }

    const indexUrl = new URL('/index.html', url.origin);
    return env.ASSETS.fetch(new Request(indexUrl, request));
  },
};
