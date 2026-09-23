import { watchEffect } from 'vue'

export const SITE_NAME = 'RisingCompute'
// Must match the domain Vercel actually serves. risingcompute.in 308-redirects
// to www, so canonicals/sitemap/JSON-LD point at www too — otherwise every
// canonical names a URL that immediately redirects.
export const SITE_URL = 'https://www.risingcompute.in'
// 1200x630 card used for link previews (LinkedIn, X, WhatsApp, Slack).
export const SITE_OG_IMAGE = `${SITE_URL}/og-image.png`

function upsertMeta(attr, key, content) {
  if (!content) return
  let el = document.head.querySelector(`meta[${attr}="${key}"]`)
  if (!el) {
    el = document.createElement('meta')
    el.setAttribute(attr, key)
    document.head.appendChild(el)
  }
  el.setAttribute('content', content)
}

function upsertLink(rel, href) {
  if (!href) return
  let el = document.head.querySelector(`link[rel="${rel}"]`)
  if (!el) {
    el = document.createElement('link')
    el.setAttribute('rel', rel)
    document.head.appendChild(el)
  }
  el.setAttribute('href', href)
}

function upsertJsonLd(data) {
  const id = 'seo-jsonld'
  let el = document.getElementById(id)
  if (!data) {
    if (el) el.remove()
    return
  }
  if (!el) {
    el = document.createElement('script')
    el.type = 'application/ld+json'
    el.id = id
    document.head.appendChild(el)
  }
  el.textContent = JSON.stringify(data)
}

/**
 * Sets document title, meta description, canonical link, OG/Twitter tags,
 * and a JSON-LD block for the current route. Runs on mount and whenever
 * `getMeta()`'s reactive dependencies change (e.g. async data arriving).
 *
 * The prerender script (scripts/prerender.mjs) captures the DOM *after*
 * this has run, so whatever it sets here ends up in the static HTML
 * crawlers see.
 */
export function useSeo(getMeta) {
  watchEffect(() => {
    const meta = getMeta()
    if (!meta) return

    const title = meta.title || SITE_NAME
    const description = meta.description || ''
    const canonical = meta.canonical ? `${SITE_URL}${meta.canonical}` : undefined

    document.title = title
    upsertMeta('name', 'description', description)
    upsertLink('canonical', canonical)

    const image = meta.image ? `${SITE_URL}${meta.image}` : SITE_OG_IMAGE

    upsertMeta('property', 'og:title', title)
    upsertMeta('property', 'og:description', description)
    upsertMeta('property', 'og:type', meta.ogType || 'website')
    upsertMeta('property', 'og:url', canonical)
    upsertMeta('property', 'og:site_name', SITE_NAME)
    upsertMeta('property', 'og:locale', 'en_IN')
    // twitter:card is summary_large_image, which renders as a bare text link
    // unless an image is actually supplied.
    upsertMeta('property', 'og:image', image)
    upsertMeta('property', 'og:image:width', '1200')
    upsertMeta('property', 'og:image:height', '630')
    upsertMeta('property', 'og:image:alt', title)

    upsertMeta('name', 'twitter:card', 'summary_large_image')
    upsertMeta('name', 'twitter:title', title)
    upsertMeta('name', 'twitter:description', description)
    upsertMeta('name', 'twitter:image', image)

    const robotsEl = document.head.querySelector('meta[name="robots"]')
    if (meta.noindex) {
      upsertMeta('name', 'robots', 'noindex,nofollow')
    } else if (robotsEl) {
      robotsEl.remove()
    }

    upsertJsonLd(meta.jsonLd)
  })
}
