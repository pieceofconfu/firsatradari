/**
 * FırsatRadarı Cloudflare Worker (Workers Static Assets + canlı veri önbelleği)
 *
 * Statik arayüzü Cloudflare kenar sunucularından (env.ASSETS) sunar.
 * /data/opportunities.json ve /data/social_feed.json isteklerinde GitHub
 * üzerindeki günde 2 kez güncellenen son JSON verisini 10 dk önbellekle çeker;
 * erişim hatasında paketli statik kopyaya güvenli biçimde geri döner.
 */

const GITHUB_RAW_BASE =
  'https://raw.githubusercontent.com/pieceofconfu/firsatradari/main/public';

const LIVE_DATA_PATHS = new Set([
  '/data/opportunities.json',
  '/data/social_feed.json',
]);

async function fetchLiveJsonOrFallback(pathname, request, env) {
  const upstreamUrl = `${GITHUB_RAW_BASE}${pathname}`;
  try {
    const upstream = await fetch(upstreamUrl, {
      cf: { cacheTtl: 600, cacheEverything: true },
      headers: { Accept: 'application/json' },
    });
    if (!upstream.ok) {
      return env.ASSETS.fetch(request);
    }
    const headers = new Headers();
    headers.set('Content-Type', 'application/json; charset=utf-8');
    headers.set('Cache-Control', 'public, max-age=300, s-maxage=600');
    headers.set('X-FirsatRadari-Source', 'github-live');
    return new Response(upstream.body, { status: 200, headers });
  } catch {
    return env.ASSETS.fetch(request);
  }
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);

    if (request.method === 'GET' && LIVE_DATA_PATHS.has(url.pathname)) {
      return fetchLiveJsonOrFallback(url.pathname, request, env);
    }

    const assetResponse = await env.ASSETS.fetch(request);
    if (assetResponse.status !== 404) {
      return assetResponse;
    }

    // SPA fallback
    const indexUrl = new URL('/index.html', url.origin);
    return env.ASSETS.fetch(new Request(indexUrl, request));
  },
};
