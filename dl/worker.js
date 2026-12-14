// dl.xhti.com.cn 下载服务（Cloudflare Worker：xhti-dl）喵～
// 国内直连 GitHub 很慢：这里由 Cloudflare 去 GitHub 发布页取文件，再经 EdgeOne（dl.xhti.com.cn）缓存后发给用户喵～
// 只转发 Calvert-Jiang/xhti-fetch 的发布文件，不是通用代理喵～
//
//   /fetch/latest.json、/fetch/latest-<n>.json  最新版本号和文件列表（跟着 GitHub 最新 Release 走）
//   /fetch/latest/<kind>                  跳到最新版的某个文件（kind 见 KINDS）
//   /fetch/<tag>/<文件名>                 真正的下载（支持断点续传，内容不变所以可以长期缓存）
//   /mc/<文件名>                          MC 服务器的整合包 / 懒人包（R2 桶 xhti-mc）
//   其他路径                              跳回官网的 XHTI Fetch 页面

const REPO = 'Calvert-Jiang/xhti-fetch';
const GH = `https://github.com/${REPO}`;
const UA = { 'user-agent': 'xhti-website-download' };

// 文件名规则和发布流水线一致：XHTI-Fetch-<版本>-<平台>.<后缀>喵～
const KINDS = {
  'windows-setup': (v) => `XHTI-Fetch-${v}-windows-x64-setup.exe`,
  'windows-portable': (v) => `XHTI-Fetch-${v}-windows-x64-portable.zip`,
  'macos': (v) => `XHTI-Fetch-${v}-macos-universal.dmg`,
  'linux': (v) => `XHTI-Fetch-${v}-linux-x64.tar.gz`,
  'extension': (v) => `XHTI-Fetch-${v}-browser-extension.zip`,
};
const TAG_RE = /^v\d+(\.\d+){1,3}$/;
const NAME_RE = /^XHTI-Fetch-[0-9.]+-[a-z0-9-]+\.(exe|zip|dmg|tar\.gz)$/;

const json = (data, status = 200, cache = 'public, max-age=300') =>
  new Response(JSON.stringify(data), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': cache, 'access-control-allow-origin': '*' },
  });

// 不走 GitHub API（匿名每小时只有 60 次），看 releases/latest 跳到哪个标签就行喵～
async function latestTag() {
  const r = await fetch(`${GH}/releases/latest`, { redirect: 'manual', headers: UA, cf: { cacheTtl: 300, cacheEverything: true } });
  const m = (r.headers.get('location') || '').match(/\/releases\/tag\/([^/?#]+)$/);
  if (!m || !TAG_RE.test(m[1])) throw new Error('找不到最新版本');
  return m[1];
}

async function fileSize(tag, name) {
  const r = await fetch(`${GH}/releases/download/${tag}/${name}`, { method: 'HEAD', headers: UA, cf: { cacheTtl: 3600, cacheEverything: true } });
  return r.ok ? Number(r.headers.get('content-length')) || null : null;
}

export default { fetch: handle };

// /mc/<文件名>：Minecraft 服务器的整合包和懒人包，放在 R2 桶 xhti-mc 里喵～
// EdgeOne 缓存很久，更新时要换新文件名喵～
const MC_RE = /^[A-Za-z0-9][A-Za-z0-9._-]*\.(mrpack|zip)$/;

async function mcFile(request, env, parts) {
  const notFound = () => new Response('Not Found', { status: 404, headers: { 'cache-control': 'no-store' } });
  if (parts.length !== 1 || !MC_RE.test(parts[0])) return notFound();
  const [name] = parts;
  const meta = await env.MC.head(name);
  if (!meta) return notFound();

  const out = new Headers({
    'content-type': 'application/octet-stream',
    'content-disposition': `attachment; filename="${name}"`,
    'accept-ranges': 'bytes',
    'cache-control': 'public, max-age=3600',
    etag: meta.httpEtag,
    'last-modified': meta.uploaded.toUTCString(),
    'x-content-type-options': 'nosniff',
  });

  // 断点续传：只支持单段 Range，其他写法按整个文件返回喵～
  let status = 200, offset = 0, length = meta.size;
  const m = (request.headers.get('range') || '').match(/^bytes=(\d*)-(\d*)$/);
  if (m && (m[1] || m[2])) {
    const start = m[1] ? Number(m[1]) : Math.max(meta.size - Number(m[2]), 0);
    const end = m[1] && m[2] ? Math.min(Number(m[2]), meta.size - 1) : meta.size - 1;
    if (start >= meta.size || start > end) {
      return new Response(null, { status: 416, headers: { 'content-range': `bytes */${meta.size}`, 'cache-control': 'no-store' } });
    }
    status = 206; offset = start; length = end - start + 1;
    out.set('content-range', `bytes ${start}-${end}/${meta.size}`);
  }
  out.set('content-length', String(length));

  if (request.method === 'HEAD') return new Response(null, { status, headers: out });
  const obj = await env.MC.get(name, { range: { offset, length } });
  return obj ? new Response(obj.body, { status, headers: out }) : notFound();
}

async function handle(request, env) {
  if (!['GET', 'HEAD'].includes(request.method)) return new Response('Method Not Allowed', { status: 405 });
  const segs = new URL(request.url).pathname.split('/').filter(Boolean).map(decodeURIComponent);
  if (segs[0] === 'mc') return mcFile(request, env, segs.slice(1));
  if (segs[0] !== 'fetch') return Response.redirect('https://www.xhti.com.cn/fetch/', 302);
  const parts = segs.slice(1);

  try {
    // EdgeOne 会把这个文件缓存很久（不看 max-age，也不看 ?参数），所以网页按 5 分钟换一个地址：
    // /fetch/latest-<时间段>.json，每个时间段第一次请求都会回到这里重新查 GitHub 喵～
    if (parts.length === 1 && /^latest(-\d{1,12})?\.json$/.test(parts[0])) {
      const tag = await latestTag();
      const version = tag.slice(1);
      const files = await Promise.all(Object.entries(KINDS).map(async ([kind, make]) => {
        const name = make(version);
        return { kind, name, size: await fileSize(tag, name), url: `https://dl.xhti.com.cn/fetch/${tag}/${name}` };
      }));
      return json({ version, tag, page: `${GH}/releases/tag/${tag}`, files: files.filter((f) => f.size) });
    }

    if (parts.length === 2 && parts[0] === 'latest') {
      const make = KINDS[parts[1]];
      if (!make) return new Response('Not Found', { status: 404 });
      const tag = await latestTag();
      return new Response(null, { status: 302, headers: { location: `/fetch/${tag}/${make(tag.slice(1))}`, 'cache-control': 'public, max-age=300' } });
    }

    if (parts.length === 2 && TAG_RE.test(parts[0]) && NAME_RE.test(parts[1])) {
      const [tag, name] = parts;
      const headers = { ...UA };
      const range = request.headers.get('range');
      if (range) headers.range = range;  // 断点续传喵～
      const r = await fetch(`${GH}/releases/download/${tag}/${name}`, {
        method: request.method, headers, cf: { cacheTtl: 86400 * 30, cacheEverything: true },
      });
      if (r.status === 404) return new Response('Not Found', { status: 404 });
      if (!r.ok && r.status !== 206) return new Response('Bad Gateway', { status: 502 });
      const out = new Headers();
      for (const h of ['content-length', 'content-range', 'accept-ranges', 'etag', 'last-modified']) {
        const v = r.headers.get(h); if (v) out.set(h, v);
      }
      out.set('content-type', 'application/octet-stream');
      out.set('content-disposition', `attachment; filename="${name}"`);
      out.set('cache-control', 'public, max-age=31536000, immutable');  // 带版本号的文件不会变喵～
      out.set('x-content-type-options', 'nosniff');
      return new Response(request.method === 'HEAD' ? null : r.body, { status: r.status, headers: out });
    }

    return Response.redirect('https://www.xhti.com.cn/fetch/', 302);
  } catch (e) {
    return json({ error: String(e.message || e) }, 502, 'no-store');
  }
}
