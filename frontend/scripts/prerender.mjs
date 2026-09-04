// Runs after `vite build`. Boots the built app locally (via `vite preview`,
// proxied to a real Django API), visits every static + dynamic route with a
// headless browser, and overwrites each route's HTML with the fully
// rendered DOM. This is what lets non-JS crawlers (search engines that don't
// render JS, and most AI/LLM crawlers) see real page content instead of an
// empty `<div id="app">` shell.
//
// Also emits dist/sitemap.xml, dist/robots.txt, and dist/llms.txt from the
// same live content.
import { preview } from 'vite'
import { chromium } from 'playwright'
import { mkdir, writeFile } from 'node:fs/promises'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const __dirname = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(__dirname, '..')
const distDir = path.join(root, 'dist')

// Must match src/composables/useSeo.js — the apex 308-redirects to www, so
// sitemap/robots/llms entries name www to avoid pointing crawlers at a redirect.
const SITE_URL = 'https://www.risingcompute.in'
const API_BASE = process.env.PRERENDER_API_BASE || 'https://backend.risingcompute.in'
const PORT = 4173
// Set PRERENDER=0 to build the SPA without DOM snapshots.
const SKIP_PRERENDER = process.env.PRERENDER === '0'

const STATIC_ROUTES = ['/', '/about', '/products', '/technology', '/careers', '/blog', '/contact']

async function fetchJson(url) {
  // Bounded so an unreachable or slow backend can't hang the whole build.
  const res = await fetch(url, { signal: AbortSignal.timeout(20000) })
  if (!res.ok) throw new Error(`${url} -> HTTP ${res.status}`)
  return res.json()
}

async function launchBrowser() {
  // Playwright's bundled Chromium can't start on Vercel's build image -- the
  // download succeeds but the binary is missing shared libraries, so the
  // launch throws and prerendering silently degrades to an SPA shell.
  // @sparticuz/chromium is the same browser packaged with those libraries
  // statically linked for Amazon Linux, which is what Vercel builds on.
  if (process.env.VERCEL) {
    try {
      const { default: packaged } = await import('@sparticuz/chromium')
      const executablePath = await packaged.executablePath()
      console.log('[prerender] using @sparticuz/chromium at', executablePath)
      return await chromium.launch({ executablePath, args: packaged.args })
    } catch (err) {
      console.warn('[prerender] @sparticuz/chromium unavailable:', err.message)
      console.warn('[prerender] falling back to the bundled browser')
    }
  }
  return chromium.launch()
}

async function renderRoutes(baseUrl, routes) {
  const browser = await launchBrowser()
  const page = await browser.newPage()
  page.on('pageerror', (err) => console.warn('[prerender] page error:', err.message))
  try {
    for (const route of routes) {
      await page.goto(baseUrl + route, { waitUntil: 'networkidle', timeout: 30000 })
      await page.waitForTimeout(300) // let Vue's post-fetch DOM patch + useSeo settle
      const html = '<!doctype html>\n' + (await page.content())
      const outPath = route === '/'
        ? path.join(distDir, 'index.html')
        : path.join(distDir, route.replace(/^\//, ''), 'index.html')
      await mkdir(path.dirname(outPath), { recursive: true })
      await writeFile(outPath, html)
      console.log(`[prerender] ${route} -> ${path.relative(distDir, outPath)}`)
    }
  } finally {
    await browser.close()
  }
}

function buildRobots() {
  const aiBots = [
    'GPTBot', 'ChatGPT-User', 'OAI-SearchBot',
    'ClaudeBot', 'Claude-Web', 'anthropic-ai',
    'PerplexityBot', 'Perplexity-User',
    'Google-Extended', 'CCBot', 'Bytespider',
    'Applebot-Extended', 'Amazonbot', 'meta-externalagent', 'Diffbot',
  ]
  const lines = ['User-agent: *', 'Allow: /', '']
  lines.push('# AI / LLM crawlers — explicitly allowed so agents can read and cite this site')
  for (const bot of aiBots) {
    lines.push(`User-agent: ${bot}`, 'Allow: /', '')
  }
  lines.push(`Sitemap: ${SITE_URL}/sitemap.xml`)
  return lines.join('\n') + '\n'
}

function buildSitemap(products, posts) {
  const today = new Date().toISOString().slice(0, 10)
  // Product and marketing pages change when the catalogue does; posts are
  // dated by their own published_at and rarely change afterwards.
  const entries = [
    ...STATIC_ROUTES.map((p) => ({
      loc: `${SITE_URL}${p}`,
      priority: p === '/' ? '1.0' : p === '/products' ? '0.9' : '0.7',
      changefreq: 'weekly',
      lastmod: today,
    })),
    ...products.map((p) => ({
      loc: `${SITE_URL}/products/${p.slug}`,
      priority: '0.9',
      changefreq: 'monthly',
      lastmod: today,
    })),
    ...posts.map((p) => ({
      loc: `${SITE_URL}/blog/${p.slug}`,
      priority: '0.6',
      changefreq: 'yearly',
      lastmod: p.published_at,
    })),
  ]
  const body = entries.map((e) => `  <url>
    <loc>${e.loc}</loc>${e.lastmod ? `\n    <lastmod>${String(e.lastmod).slice(0, 10)}</lastmod>` : ''}
    <changefreq>${e.changefreq}</changefreq>
    <priority>${e.priority}</priority>
  </url>`).join('\n')
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${body}\n</urlset>\n`
}

function buildLlmsTxt(products, posts) {
  const productLines = products.map((p) => `- [${p.name}](${SITE_URL}/products/${p.slug}): ${p.tagline}`).join('\n')
  const postLines = posts.map((p) => `- [${p.title}](${SITE_URL}/blog/${p.slug}): ${p.excerpt}`).join('\n')
  return `# RisingCompute

> Parallel hardware architectures and IP cores for AI, space, and robotics. Designed in India, flown in orbit.

RisingCompute designs semiconductor IP cores — not chips — that customers license and integrate into their own FPGA/ASIC designs. The founding team built flight computation systems in the SSPACE lab at IIST before productising the same IP for the open market.

## Products
${productLines || '(none published yet)'}

## Company
- [About](${SITE_URL}/about) — founding team and mission
- [Technology](${SITE_URL}/technology) — architecture principles
- [Careers](${SITE_URL}/careers) — open roles
- [Contact](${SITE_URL}/contact) — start an evaluation, contact@risingcompute.in

## Insights (blog)
${postLines || '(none published yet)'}
`
}

async function main() {
  console.log('[prerender] fetching live content from', API_BASE)
  let products = []
  let posts = []
  try {
    ;[products, posts] = await Promise.all([
      fetchJson(`${API_BASE}/api/products/`),
      fetchJson(`${API_BASE}/api/posts/`),
    ])
  } catch (err) {
    console.warn('[prerender] WARNING: could not reach the API — dynamic product/blog pages and sitemap entries will be skipped.')
    console.warn('[prerender]', err.message)
  }

  const routes = [
    ...STATIC_ROUTES,
    ...products.map((p) => `/products/${p.slug}`),
    ...posts.map((p) => `/blog/${p.slug}`),
  ]

  // Prerendering is a progressive enhancement: it needs a working Chromium,
  // which isn't guaranteed on every build host (Vercel's build image has no
  // Playwright browser cache and lacks some of Chromium's shared libraries).
  // If it can't run, ship the plain SPA rather than failing the deploy — the
  // site works either way, only crawler-visible HTML is lost.
  if (SKIP_PRERENDER) {
    console.log('[prerender] PRERENDER=0 — skipping DOM snapshots')
  } else {
    let server
    try {
      console.log(`[prerender] starting preview server on :${PORT}`)
      server = await preview({ root, preview: { port: PORT, host: '127.0.0.1', strictPort: true } })
      server.printUrls()
      await renderRoutes(`http://127.0.0.1:${PORT}`, routes)
      console.log('[prerender]', routes.length, 'pages prerendered')
    } catch (err) {
      console.warn('[prerender] WARNING: prerendering failed — shipping the SPA shell instead.')
      console.warn('[prerender]', err.message)
    } finally {
      await server?.close()
    }
  }

  // These are written regardless: they're built from the API response, not
  // from the browser, and they're the part crawlers rely on most.
  await writeFile(path.join(distDir, 'robots.txt'), buildRobots())
  await writeFile(path.join(distDir, 'sitemap.xml'), buildSitemap(products, posts))
  await writeFile(path.join(distDir, 'llms.txt'), buildLlmsTxt(products, posts))
  console.log('[prerender] wrote robots.txt, sitemap.xml, llms.txt')
}

main().catch((err) => {
  // Never fail the production build over SEO tooling.
  console.error('[prerender] failed:', err)
})
