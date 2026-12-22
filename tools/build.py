import ast, html as _html, json, re, subprocess
from datetime import date
"""Build the Zante Beauty pages.

Every page shares one head, header, footer, bag and review form. Only the page body differs.
Edit the bodies in src/pages/*.html and the shared parts below, then run:

    python3 tools/build.py

It writes index.html, shop.html, hair-drop.html, hair-guide.html, our-story.html and faqs.html in the repo root.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src' / 'pages'

NAV = [
    ('half-wig.html', '<span class="hx-dot hx-dot--xs" aria-hidden="true">H</span>Half Wig'),
    ('u-part-wig.html', '<span class="hx-dot hx-dot--xs" aria-hidden="true">U</span>U-Part Wig'),
    ('hair-guide.html', 'Hair Guide'),
    ('hair-drop.html', 'Seasonal Drops'),
    ('our-story.html', 'Our Story'),
    ('faqs.html', 'FAQs'),
]

PAGES = {
    # file: (body source, <title>, meta description, active nav file)
    # Titles: the words people search for first, the brand last, about 60 characters. Descriptions: about 150 characters.
    'index.html': ('index.html', 'Kinky Straight Half Wigs & U-Part Wigs, South Africa | Zante Beauty', 'Kinky straight Half Wigs and U-Part Wigs in 100% virgin human hair. Glueless, no lace, removable and pre-washed. From R2 900, delivered across South Africa.', None),
    'half-wig.html': ('half-wig.html', 'Kinky Straight Half Wig, Glueless 100% Human Hair | Zante Beauty', 'The Zante Half Wig: a glueless kinky straight half wig in 100% virgin human hair that blends with your own hairline. 10 to 22 inches, from R2 900.', 'half-wig.html'),
    'u-part-wig.html': ('u-part-wig.html', 'Kinky Straight U-Part Wig, Glueless 100% Human Hair | Zante Beauty', 'The Zante U-Part Wig: a glueless kinky straight U-part wig in 100% virgin human hair, for a natural middle or side parting. 10 to 22 inches, from R3 000.', 'u-part-wig.html'),
    'shop.html': ('shop.html', 'Shop Kinky Straight Human Hair Wigs Online | Zante Beauty', 'Shop the Zante Half Wig and U-Part Wig: kinky straight, 100% virgin human hair, 180% density, 10 to 22 inches. Pay by card. Delivered across South Africa.', 'shop.html'),
    'hair-drop.html': ('hair-drop.html', 'Wig Delivery, Order Dates and Seasonal Drops | Zante Beauty', 'Order by the first or third Monday at 18:00 and get your Zante wig in 3 to 4 weeks. Aramex, PAXI and PostNet delivery across South Africa, with order updates.', 'hair-drop.html'),
    'hair-guide.html': ('hair-guide.html', 'Half Wig vs U-Part Wig: Which Is Right for You? | Zante Beauty', 'Half Wig or U-Part Wig? Compare leave-out, parting and styling, see our kinky straight texture up close, and learn how to silk press your unit at home.', 'hair-guide.html'),
    'our-story.html': ('our-story.html', 'Our Story: Born From a Mother and Daughter Bond | Zante Beauty', 'Zante Beauty began in 2021 with a mother and daughter, Zama and Asante. We make kinky straight wigs that work with your natural texture. Read our story.', 'our-story.html'),
    'privacy.html': ('privacy.html', 'Privacy Policy (POPIA) | Zante Beauty', 'How Zante Beauty collects, uses and protects your personal information under POPIA.', None),
    'terms.html': ('terms.html', 'Terms and Conditions | Zante Beauty', 'Zante Beauty terms and conditions under the Consumer Protection Act and ECTA: orders, cancellations, the 7-day cooling-off period, returns and refunds.', None),
    'order.html': ('order.html', 'Your order · Zante Beauty', 'Your Zante Beauty order and payment.', None),
    'pay.html': ('pay.html', 'Secure payment · Zante Beauty', 'Taking you to the secure Yoco payment page.', None),
    'test-payment.html': ('test-payment.html', 'Payment test · Zante Beauty', 'Test item for card payments.', None),   # TEST PRODUCT
    '404.html': ('404.html', 'Page not found | Zante Beauty', 'This page could not be found.', None),
    'faqs.html': ('faqs.html', 'Wig FAQs: Styling, Silk Press, Delivery and Returns | Zante Beauty', 'Answers about Zante kinky straight wigs: Half Wig or U-Part, 100% human hair, silk pressing, true length, delivery options and returns.', 'faqs.html'),
}

# ---------- search engine settings ----------
# Search Console / Bing Webmaster Tools, "HTML tag" method: paste only the content="..." code here, then rebuild and deploy.
GOOGLE_SITE_VERIFICATION = ''
BING_SITE_VERIFICATION = ''
# The brand's social profiles, full URLs. Search engines use them to link the brand to its profiles (schema.org sameAs).
SOCIAL = []   # e.g. ['https://www.instagram.com/<handle>', 'https://www.tiktok.com/@<handle>']
# Fonts are served from this site (assets/fonts), so there is no request to Google's font servers.
FONT_CSS = re.sub(r'\s+', ' ', (ROOT / 'assets' / 'fonts' / 'fonts.css').read_text()).strip()
PRELOAD = {   # the first large photo on the page, fetched early so it shows sooner (Largest Contentful Paint)
    'index.html': ('n-hero-half', '(max-width: 760px) 46vw, 530px'),
    'half-wig.html': ('n-ph-1', '(max-width: 860px) 100vw, 560px'),
    'u-part-wig.html': ('n-pu-1', '(max-width: 860px) 100vw, 560px'),
}

ICON_CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>'


def head(title, desc, out=''):
    verify = ''.join([
        f'\n<meta name="google-site-verification" content="{GOOGLE_SITE_VERIFICATION}">' if GOOGLE_SITE_VERIFICATION else '',
        f'\n<meta name="msvalidate.01" content="{BING_SITE_VERIFICATION}">' if BING_SITE_VERIFICATION else ''])
    pre = ''
    if out in PRELOAD:
        img, sizes = PRELOAD[out]
        pre = ('\n<link rel="preload" as="image" type="image/webp" fetchpriority="high" '
               f'imagesrcset="assets/img/{img}-360.webp 360w, assets/img/{img}-600.webp 600w, assets/img/{img}-1000.webp 1000w" imagesizes="{sizes}">')
    desc = _html.escape(desc)
    return f'''<!doctype html>
<html lang="en-ZA" data-mode="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="robots" content="noindex, nofollow">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="description" content="{desc}">{verify}
<meta name="theme-color" content="#FAF7F5">
<link rel="icon" type="image/svg+xml" href="assets/brand/zante-app-icon.svg">
<link rel="preload" href="/assets/fonts/dm-sans-normal-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/cormorant-garamond-normal-latin.woff2" as="font" type="font/woff2" crossorigin>{pre}
<style>{FONT_CSS}</style>
<link rel="stylesheet" href="assets/css/zante.css">
<script>
  /* Supabase keys go here once the project exists. Empty = reviews are kept on this device only. */
  window.ZANTE_CONFIG = {{ supabaseUrl: '', supabaseAnonKey: '', paymentsUrl: 'https://xkflopzzkxwaubkeryni.supabase.co/functions/v1/Yoco' }};
  /* Card payments: paymentsUrl = https://<project>.supabase.co/functions/v1/yoco (see supabase/README.md). Empty = WhatsApp ordering only. */
</script>
</head>'''


def header(active, is_home):
    def links(items):
        out = []
        for href, label in items:
            cur = ' aria-current="page"' if href == active else ''
            out.append(f'<a href="{href}"{cur}>{label}</a>')
        return ''.join(out)
    intro = '''
<!-- animated intro (homepage, once per visit) -->
<div class="zi" id="zIntro" aria-hidden="true">
  <svg class="zi-silk" viewBox="0 0 1440 400" preserveAspectRatio="none">
    <defs><linearGradient id="zig" x1="0" x2="1"><stop offset="0" stop-color="#C79BB8" stop-opacity="0"/><stop offset=".4" stop-color="#C79BB8" stop-opacity=".7"/><stop offset="1" stop-color="#C9CFE0" stop-opacity=".5"/></linearGradient></defs>
    <path class="zi-r1" d="M-40 250 C 220 120, 460 330, 740 220 S 1200 100, 1480 200" stroke="url(#zig)"/>
    <path class="zi-r2" d="M-40 280 C 240 170, 480 360, 760 250 S 1220 140, 1480 240" stroke="url(#zig)"/>
  </svg>
  <div class="zi-mark">
    <span class="zi-pearls"><i></i><i></i><i></i><i></i><i></i></span>
    <span class="zi-word">ZANTE</span>
    <span class="zi-sub">Beauty</span>
    <span class="zi-tag">Your way. For every beautiful you.</span>
  </div>
  <button class="zi-skip" type="button" tabindex="-1">Skip</button>
</div>
''' if is_home else ''
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
{intro}
<!-- one slim announcement bar -->
<div class="announce">
  <p><span data-drop-icon></span><a href="hair-drop.html"><b data-drop-name>The next seasonal drop</b></a> · order by <span data-drop-date>Monday</span>, 18:00</p>
</div>

<header class="header hdr3" id="header">
  <div class="hdr3-in">
    <a class="logo" href="index.html" aria-label="Zante Beauty, home"><span class="logo-z">Zante</span><span class="logo-b">Beauty</span></a>
    <nav class="hdr3-nav" aria-label="Main">{links(NAV)}</nav>
    <div class="hdr3-actions">
      <button class="icon-btn" type="button" data-search-open aria-label="Search">
        <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      </button>
      <button class="icon-btn theme-btn" id="themeBtn" type="button" aria-label="Switch to dark mode">
        <svg class="i-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5Z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>
        <svg class="i-sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M12 2.5v2.2M12 19.3v2.2M2.5 12h2.2M19.3 12h2.2M5.3 5.3l1.6 1.6M17.1 17.1l1.6 1.6M5.3 18.7l1.6-1.6M17.1 6.9l1.6-1.6" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      </button>
      <button class="icon-btn bag-btn" id="bagBtn" type="button" aria-label="Open bag, 0 items">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 8h14l-1 12H6L5 8Z M9 8V6a3 3 0 0 1 6 0v2" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>
        <span class="bag-count" id="bagCount">0</span>
      </button>
      <button class="burger" id="burger" type="button" aria-label="Open menu" aria-expanded="false" aria-controls="mnav"><span></span><span></span></button>
    </div>
  </div>
  <nav class="mnav" id="mnav" aria-label="Mobile">
    <a href="index.html"{' aria-current="page"' if is_home else ''}>Home</a>{links(NAV)}
    <button type="button" id="themeBtnM">Dark mode</button>
  </nav>
</header>

<main id="main">
'''


DIFF = '''
<!-- the difference, on every page -->
<section class="diff3" aria-labelledby="diffTitle">
  <div class="diff3-in">
    <h2 class="diff3-t" id="diffTitle">Half Wig or U-Part?</h2>
    <p class="diff3-h"><span class="hx-dot" aria-hidden="true">H</span><span><b>Half Wig:</b> Your everyday style, without the effort</span></p>
    <p class="diff3-h"><span class="hx-dot" aria-hidden="true">U</span><span><b>U-Part Wig:</b> The blend you love, the freedom you need</span></p>
    <a class="z-link" href="index.html#guide">Compare them <span aria-hidden="true">→</span></a>
  </div>
</section>
'''

FAB = '''
<!-- floating buttons -->
<div class="fab3">
  <div class="fab3-more" id="fabMore">
  <a class="fab3-btn fab3-wa" href="https://wa.me/27686954639" target="_blank" rel="noopener" aria-label="Chat to Zante Beauty on WhatsApp">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.3 20.7l4.4-1.1A8.8 8.8 0 1 0 12 3.2Z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><path d="M9 8.3c.3-.6.6-.6.9-.6h.5c.2 0 .4 0 .6.5l.7 1.6c.1.2.1.4 0 .6l-.5.6c-.1.2-.2.3 0 .6.4.7 1.4 1.8 2.6 2.3.3.1.4.1.6-.1l.6-.7c.2-.2.4-.2.6-.1l1.5.7c.2.1.4.2.4.4 0 .3 0 1-.4 1.4-.4.4-1.2.9-2.2.8-1-.1-2.8-.7-4.3-2.2S8.6 11.2 8.4 10.3c-.2-.9.3-1.6.6-2Z" fill="currentColor"/></svg>
  </a>
  <a class="fab3-btn fab3-mail" href="mailto:zantebeauty@outlook.com" aria-label="Email Zante Beauty">
    <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M4.5 7.5l7.5 6 7.5-6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>
  </a>
  </div>
  <button class="fab3-btn fab3-toggle" type="button" aria-expanded="false" aria-controls="fabMore" aria-label="Contact us: WhatsApp or email">
    <svg class="i-chat" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5h16v10H9l-4.5 3.5v-3.5H4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>
    <svg class="i-close" viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>
  </button>
  <button class="fab3-btn fab3-top" type="button" aria-label="Back to top">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M6 11l6-6 6 6" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </button>
</div>
'''


def footer(page='index.html'):
    diff = '' if page in ('index.html', 'hair-guide.html', 'shop.html', 'order.html', 'pay.html', 'test-payment.html') else DIFF
    return diff + f'''</main>

<footer class="footer">
<div class="silk silk--foot" aria-hidden="true">
  <svg viewBox="0 0 1440 260" preserveAspectRatio="none">
    <defs>
      <linearGradient id="sfa" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#C79BB8" stop-opacity=".0"/><stop offset=".25" stop-color="#C79BB8" stop-opacity=".55"/><stop offset=".7" stop-color="#D9B6CC" stop-opacity=".5"/><stop offset="1" stop-color="#C79BB8" stop-opacity=".15"/></linearGradient>
      <linearGradient id="sfb" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#C9CFE0" stop-opacity=".5"/><stop offset=".5" stop-color="#E4DDF0" stop-opacity=".55"/><stop offset="1" stop-color="#BFC9DA" stop-opacity=".45"/></linearGradient>
      <linearGradient id="sfc" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#F1DDE8" stop-opacity=".7"/><stop offset=".6" stop-color="#E9CFDF" stop-opacity=".6"/><stop offset="1" stop-color="#F5E7EF" stop-opacity=".7"/></linearGradient>
      <radialGradient id="sfp" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#F6EEF3"/><stop offset="1" stop-color="#D9C5D3"/></radialGradient>
    </defs>
    <g class="w1"><path d="M0 150 C 220 70, 420 210, 700 140 S 1180 60, 1440 120 L1440 260 L0 260 Z" fill="url(#sfb)"/></g>
    <g class="w2"><path d="M0 190 C 260 120, 480 250, 760 180 S 1200 110, 1440 170 L1440 260 L0 260 Z" fill="url(#sfa)"/></g>
    <g class="w3"><path d="M0 225 C 300 175, 560 260, 860 215 S 1250 165, 1440 205 L1440 260 L0 260 Z" fill="url(#sfc)"/></g>
    <path d="M0 160 C 240 85, 440 215, 720 148 S 1190 72, 1440 130" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.2"/>
    <path d="M0 198 C 270 132, 500 252, 780 188 S 1210 122, 1440 178" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1"/>
    <g fill="#fff" class="sparkle"><circle cx="180" cy="150" r="1.6"/><circle cx="410" cy="196" r="1.2"/><circle cx="640" cy="160" r="1.8"/><circle cx="905" cy="128" r="1.3"/><circle cx="1120" cy="104" r="1.7"/><circle cx="1330" cy="150" r="1.2"/><circle cx="300" cy="212" r="1"/><circle cx="1010" cy="190" r="1.1"/></g>
    <g class="pearls"><circle cx="1240" cy="150" r="9" fill="url(#sfp)"/><circle cx="252" cy="178" r="6" fill="url(#sfp)"/><circle cx="820" cy="206" r="5" fill="url(#sfp)"/></g>
  </svg>
</div>

  <div class="wrap footer-in">
    <div class="footer-brand">
      <a class="logo" href="index.html" aria-label="Zante Beauty, home"><span class="logo-z">Zante</span><span class="logo-b">Beauty</span></a>
      <p>Your styling freedom. Wear it your way.</p>
    </div>
    <nav aria-label="Shop links"><p class="foot-h">Shop</p><a href="half-wig.html"><span class="hx-dot hx-dot--xs" aria-hidden="true">H</span>The Half Wig</a><a href="u-part-wig.html"><span class="hx-dot hx-dot--xs" aria-hidden="true">U</span>The U-Part Wig</a><a href="hair-drop.html"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5" width="17" height="15" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>Seasonal Drops</a><a href="hair-guide.html"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 5.6c2.6-1 5.4-.9 8 .9 2.6-1.8 5.4-1.9 8-.9v13.5c-2.6-1-5.4-.9-8 .9-2.6-1.8-5.4-1.9-8-.9z"/><path d="M12 6.5v13.4"/></svg>Hair Guide</a></nav>
    <nav aria-label="Help links"><p class="foot-h">Help</p><a href="faqs.html"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M9.7 9.6a2.4 2.4 0 1 1 3.3 2.2c-.6.3-1 .9-1 1.6v.3"/><path d="M12 16.6h.01"/></svg>FAQs</a><a href="hair-drop.html#delivery"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M2.8 6.5h10.4v9H2.8z"/><path d="M13.2 9.5h4l3 3.2v2.8h-7"/><circle cx="7" cy="17" r="1.9"/><circle cx="17" cy="17" r="1.9"/></svg>Shipping and delivery</a><a href="terms.html#t-returns"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M5 9.5h9.5a5 5 0 0 1 0 10H9"/><path d="M8.5 6 5 9.5 8.5 13"/></svg>Returns and refunds</a><a href="privacy.html"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.5 19 6.3v5.2c0 4.3-3 7.6-7 9-4-1.4-7-4.7-7-9V6.3z"/><path d="m9 12 2 2 4-4"/></svg>Privacy policy</a><a href="terms.html"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3.5h7l4 4v12.5a.5.5 0 0 1-.5.5h-10.5a.5.5 0 0 1-.5-.5V4a.5.5 0 0 1 .5-.5z"/><path d="M14 3.5V8h4M9 12.5h6M9 16h6"/></svg>Terms and conditions</a></nav>
    <div class="foot-contact"><p class="foot-h">Contact</p>
      <p class="foot-row"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3.2a8.8 8.8 0 0 0-7.6 13.2L3.3 20.7l4.4-1.1A8.8 8.8 0 1 0 12 3.2Z"/><path d="M9 8.3c.3-.6.6-.6.9-.6h.5c.2 0 .4 0 .6.5l.7 1.6c.1.2.1.4 0 .6l-.5.6c-.1.2-.2.3 0 .6.4.7 1.4 1.8 2.6 2.3.3.1.4.1.6-.1l.6-.7c.2-.2.4-.2.6-.1l1.5.7c.2.1.4.2.4.4 0 .3 0 1-.4 1.4-.4.4-1.2.9-2.2.8-1-.1-2.8-.7-4.3-2.2S8.6 11.2 8.4 10.3c-.2-.9.3-1.6.6-2Z" fill="currentColor" stroke="none"/></svg><span>WhatsApp <a href="https://wa.me/27686954639" target="_blank" rel="noopener">+27 68 695 4639</a></span></p>
      <p class="foot-row"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><rect x="3.5" y="5.5" width="17" height="13" rx="2.5"/><path d="m4.5 7.5 7.5 5.5 7.5-5.5"/></svg><span>Email <a href="mailto:zantebeauty@outlook.com">zantebeauty@outlook.com</a></span></p>
      <p class="foot-row"><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/></svg><span>Each drop closes on the first or third Monday of the month at 18:00 SAST. Delivery takes 3 to 4 weeks.</span></p>
    </div>
  </div>
  <div class="wrap footer-base">
    <p>© <span id="year">2026</span> Zante Beauty, a trading name of Zamasante Suppliers (Pty) Ltd. Reg. 2021/430581/07.</p>
  </div>
</footer>

<!-- bag -->
<div class="scrim" id="scrim" hidden></div>
<aside class="drawer" id="bag" aria-label="Your bag" aria-hidden="true">
  <div class="drawer-head"><h2>Your bag</h2><button class="icon-btn" id="bagClose" type="button" aria-label="Close bag">{ICON_CLOSE}</button></div>
  <p class="bag-drop">Allocated to <b data-drop-name>the next drop</b></p>
  <div class="drawer-body">
  <ul class="bag-list" id="bagList"></ul>
  <div class="bag-upsell" id="bagUpsell"></div>
  <form class="co" id="checkoutForm" novalidate hidden>
    <fieldset class="co-set">
      <legend class="co-h"><span>1</span>Delivery</legend>
      <div class="co-opts" id="coOpts"></div>
    </fieldset>
    <fieldset class="co-set">
      <legend class="co-h"><span>2</span>Your details</legend>
      <div class="co-row">
        <label class="co-f"><span>First name</span><input id="coFirst" name="given-name" autocomplete="given-name" required></label>
        <label class="co-f"><span>Surname</span><input id="coLast" name="family-name" autocomplete="family-name" required></label>
      </div>
      <label class="co-f"><span>Email</span><input id="coEmail" name="email" type="email" inputmode="email" autocomplete="email" placeholder="you@example.com" required></label>
      <label class="co-f"><span>Cellphone (WhatsApp and courier SMS)</span><input id="coPhone" name="phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="e.g. 082 123 4567" required></label>
      <fieldset class="co-rc" id="coReceipt"><legend>Send my order receipt by</legend>
        <label class="co-chk"><input type="checkbox" name="receipt" value="email" checked><span>Email</span></label>
        <label class="co-chk"><input type="checkbox" name="receipt" value="whatsapp" checked><span>WhatsApp</span></label>
      </fieldset>
    </fieldset>
    <fieldset class="co-set" id="coAddrSet">
      <legend class="co-h"><span>3</span><b id="coAddrLabel">Delivery address</b></legend>
      <small class="co-hint" id="coAddrHint">Choose a delivery option above first.</small>
      <div class="co-door" id="coDoor">
        <label class="co-f"><span>Street address</span><input id="coLine1" name="address-line1" autocomplete="address-line1" placeholder="e.g. 12 Jacaranda Street"></label>
        <label class="co-f"><span>Complex, building or unit <em>optional</em></span><input id="coLine2" name="address-line2" autocomplete="address-line2" placeholder="e.g. Unit 4, Rose Court"></label>
      </div>
      <label class="co-f" id="coStoreRow" hidden><span id="coStoreLabel">PAXI point (store name)</span><input id="coStoreName" name="store" placeholder="e.g. PEP Menlyn Maine"></label>
      <div class="co-row">
        <label class="co-f"><span>Suburb <em id="coSuburbOpt" hidden>optional</em></span><input id="coSuburb" name="suburb" autocomplete="address-level3"></label>
        <label class="co-f"><span>City or town</span><input id="coCity" name="city" autocomplete="address-level2"></label>
      </div>
      <div class="co-row">
        <label class="co-f"><span>Province</span><select id="coProv" name="province" autocomplete="address-level1"><option value="">Choose</option><option>Eastern Cape</option><option>Free State</option><option>Gauteng</option><option>KwaZulu-Natal</option><option>Limpopo</option><option>Mpumalanga</option><option>Northern Cape</option><option>North West</option><option>Western Cape</option></select></label>
        <label class="co-f"><span>Postal code <em id="coPostalOpt" hidden>optional</em></span><input id="coPostal" name="postal-code" inputmode="numeric" autocomplete="postal-code" maxlength="4" placeholder="e.g. 0181"></label>
      </div>
      <label class="co-f"><span>Delivery notes <em>optional</em></span><input id="coNotes" name="notes" maxlength="160" placeholder="e.g. gate code or a landmark"></label>
    </fieldset>
  </form>
  </div>
  <div class="drawer-foot">
    <p class="bag-total"><span>Subtotal</span><b id="bagTotal">R0</b></p>
    <p class="bag-total bag-total--sub"><span>Delivery</span><b id="bagShip">Choose an option</b></p>
    <p class="bag-total bag-total--grand"><span>Total</span><b id="bagGrand">R0</b></p>
    <p class="small" id="bagPjn"></p>
    <button class="btn btn--solid btn--full" type="button" id="payCardBtn" hidden><svg class="ic" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5"/></svg>Pay now by card</button>
    <button class="btn btn--solid btn--full" type="button" id="checkoutBtn">Send my order on WhatsApp</button>
    <p class="small bag-note">Online card payment is coming soon. Your order is sent to us on WhatsApp and we confirm payment details with you.</p>
  </div>
</aside>

<!-- review form -->
<div class="modal" id="reviewModal" role="dialog" aria-modal="true" aria-labelledby="rvTitle" hidden>
  <form class="modal-box" id="reviewForm" novalidate>
    <div class="drawer-head"><h2 id="rvTitle">Write a review</h2><button class="icon-btn" type="button" data-close aria-label="Close">{ICON_CLOSE}</button></div>
    <p class="small">Your name is never shown. We use your order number only to confirm you are a Zante client. Reviews appear after we approve them. <a href="privacy.html#p-collect">How we use your information</a>.</p>
    <fieldset class="stars-in"><legend>Your rating</legend><div class="stars-row">
      <input type="radio" name="rating" id="r5" value="5" checked><label for="r5" title="5 stars">★</label>
      <input type="radio" name="rating" id="r4" value="4"><label for="r4" title="4 stars">★</label>
      <input type="radio" name="rating" id="r3" value="3"><label for="r3" title="3 stars">★</label>
      <input type="radio" name="rating" id="r2" value="2"><label for="r2" title="2 stars">★</label>
      <input type="radio" name="rating" id="r1" value="1"><label for="r1" title="1 star">★</label>
    </div></fieldset>
    <div class="field-row">
      <label class="field">Product
        <select name="product" required><option value="">Choose</option><option value="halfwig">Half Wig</option><option value="upart">U-Part Wig</option></select>
      </label>
      <label class="field">Length
        <select name="length"><option value="">Not sure</option><option>10"</option><option>12"</option><option>14"</option><option>16"</option><option>18"</option><option>20"</option><option>22"</option></select>
      </label>
    </div>
    <label class="field">Your review
      <textarea name="body" rows="4" maxlength="600" required placeholder="How does it look, feel and wear?"></textarea>
    </label>
    <div class="field-row">
      <label class="field">Order number <span class="opt">(optional)</span><input name="order_ref" maxlength="40" placeholder="e.g. ZB-2026-12-01_07"></label>
      <label class="field">City <span class="opt">(optional)</span><input name="city" maxlength="40" placeholder="e.g. Durban"></label>
    </div>
    <label class="check"><input type="checkbox" name="consent" required> I agree that Zante Beauty may show this review on its website and social media, without my name (see our <a href="terms.html#t-reviews">terms</a>).</label>
    <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
    <p class="form-msg" id="reviewMsg" role="status"></p>
    <button class="btn btn--solid btn--full" type="submit">Submit review</button>
  </form>
</div>

<!-- quick view -->
<div class="qv" id="quickView" role="dialog" aria-modal="true" aria-labelledby="qvTitle" hidden><div class="qv-box"></div></div>

<!-- search -->
<div class="search" id="searchOverlay" role="dialog" aria-modal="true" aria-label="Search products" hidden>
  <div class="search-box">
    <div class="search-row">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>
      <label class="sr" for="searchInput">Search products</label>
      <input id="searchInput" type="search" placeholder="Search half wigs, U-parts, bonnets…" autocomplete="off">
      <button class="icon-btn" type="button" data-search-close aria-label="Close search">{ICON_CLOSE}</button>
    </div>
    <div class="search-results" id="searchResults"></div>
  </div>
</div>

<div class="toast" id="toast" role="status" aria-live="polite"></div>

''' + FAB + '''
<script src="assets/js/app.js"></script>
</body>
</html>
'''


SITE = 'https://zantebeauty.co.za'
LINK_RE = re.compile(r'href="(?:\./)?([a-z0-9-]+)\.html([?#][^"]*)?"')


def clean_path(name):
    return '/' if name == 'index' else '/' + name


def clean_links(html):
    """Internal links without .html: half-wig.html#help -> /half-wig#help, index.html -> /"""
    names = {k[:-5] for k in PAGES}
    return LINK_RE.sub(lambda m: f'href="{clean_path(m.group(1))}{m.group(2) or ""}"' if m.group(1) in names else m.group(0), html)


NOINDEX = {'order.html', 'pay.html', 'test-payment.html', '404.html'}
OG = {   # page: (share image, short title for previews)
    'index.html': ('og-home.jpg', 'Zante Beauty: Your hair. Your way.'),
    'half-wig.html': ('og-half-wig.jpg', 'The Half Wig by Zante Beauty, from R2 900'),
    'u-part-wig.html': ('og-u-part-wig.jpg', 'The U-Part Wig by Zante Beauty, from R3 000'),
}
OG_ALT = {
    'og-home.jpg': 'Zante Beauty: the Half Wig and the U-Part Wig, kinky straight human hair',
    'og-half-wig.jpg': 'The Zante Half Wig, kinky straight human hair, from R2 900',
    'og-u-part-wig.jpg': 'The Zante U-Part Wig, kinky straight human hair, from R3 000',
}
NAMES = {   # page: short name for breadcrumbs
    'index.html': 'Home', 'half-wig.html': 'The Half Wig', 'u-part-wig.html': 'The U-Part Wig', 'shop.html': 'Shop',
    'hair-drop.html': 'Seasonal Drops', 'hair-guide.html': 'Hair Guide', 'our-story.html': 'Our Story', 'faqs.html': 'FAQs',
    'privacy.html': 'Privacy Policy', 'terms.html': 'Terms and Conditions',
}
PAGE_TYPE = {'faqs.html': 'FAQPage', 'our-story.html': 'AboutPage', 'shop.html': 'CollectionPage'}
PRODUCT_LD = {   # page: (product id in assets/js/app.js, name, product group id)
    'half-wig.html': ('halfwig', 'The Half Wig', 'ZB-HALF'),
    'u-part-wig.html': ('upart', 'The U-Part Wig', 'ZB-UPART'),
}
# Returns as set out in the terms (clause 8): 7 days, unworn with seals intact, the customer pays the return courier.
RETURN_POLICY = {
    '@type': 'MerchantReturnPolicy', 'applicableCountry': 'ZA', 'returnPolicyCountry': 'ZA',
    'returnPolicyCategory': 'https://schema.org/MerchantReturnFiniteReturnWindow', 'merchantReturnDays': 7,
    'returnMethod': 'https://schema.org/ReturnByMail', 'returnFees': 'https://schema.org/ReturnFeesCustomerResponsibility',
    'itemCondition': 'https://schema.org/NewCondition', 'merchantReturnLink': SITE + '/terms#t-cooling',
}


def shipping(rate, days_min, days_max):
    """Made to order: up to 2 weeks to the drop cut-off, then 3 to 4 weeks before dispatch (terms, clause 5)."""
    return {'@type': 'OfferShippingDetails',
            'shippingRate': {'@type': 'MonetaryAmount', 'value': rate, 'currency': 'ZAR'},
            'shippingDestination': {'@type': 'DefinedRegion', 'addressCountry': 'ZA'},
            'deliveryTime': {'@type': 'ShippingDeliveryTime',
                             'handlingTime': {'@type': 'QuantitativeValue', 'minValue': 21, 'maxValue': 42, 'unitCode': 'DAY'},
                             'transitTime': {'@type': 'QuantitativeValue', 'minValue': days_min, 'maxValue': days_max, 'unitCode': 'DAY'}}}


SHIPPING = [shipping(90, 1, 3), shipping(60, 7, 9)]   # Aramex store to your door; PAXI store to store (the cheapest)


def app_js():
    return (ROOT / 'assets' / 'js' / 'app.js').read_text()


def app_prices(pid):
    """Lengths and prices from assets/js/app.js, so the search data always matches the shop."""
    js = app_js()
    lens = [int(x) for x in re.search(r'var L = \[([0-9, ]+)\]', js).group(1).split(',')]
    m = re.search(r"\{ id: '" + pid + r"'.*?opts: lens\(L, \[([0-9, ]+)\]\)", js, re.S)
    return list(zip(lens, [int(x) for x in m.group(1).split(',')]))


def app_faqs():
    """The FAQ list from assets/js/app.js (one place to edit), with its group names and icons."""
    js = app_js()
    faqs = ast.literal_eval(re.search(r'var FAQS = (\[.*?\n  \]);', js, re.S).group(1))
    icons = json.loads(re.search(r'var FAQ_ICON = (\{.*?\});', js).group(1))
    groups = ast.literal_eval(re.search(r'var GROUPS = (\[.*?\]);', js).group(1))
    return faqs, icons, groups


def faq_html():
    """The same markup app.js builds, written into the page so search engines read it without running JavaScript."""
    faqs, icons, groups = app_faqs()
    e = lambda t: _html.escape(t, quote=False)
    item = lambda q: f'<details class="faq-item"><summary>{e(q[0])}</summary><p>{e(q[1])}</p></details>'
    body = ''.join(f'<div class="faq-group" id="faq-{g}"><h2 class="h3 faq-gh">{icons.get(g, "")}{e(t)}</h2><div class="faq-list">'
                   + ''.join(item(q) for q in faqs if q[2] == g) + '</div></div>' for g, t in groups)
    jump = ''.join(f'<a class="chip" href="#faq-{g}">{e(t)}</a>' for g, t in groups) + '<a class="chip" href="#returns">Returns</a>'
    return body, jump


def page_text(src, cls):
    m = re.search(r'<p class="' + cls + r'">(.*?)</p>', (SRC / src).read_text(), re.S)
    return re.sub(r'\s+', ' ', _html.unescape(re.sub(r'<[^>]+>', '', m.group(1)))).strip() if m else ''


def esc_attr(v):
    return str(v).replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')


def seo_block(out, title, desc):
    url = SITE + clean_path(out[:-5])
    img, og_title = OG.get(out, ('og-home.jpg', title))
    img_url = f'{SITE}/assets/img/og/{img}'
    is_product = out in PRODUCT_LD
    tags = [
        f'<meta property="og:type" content="{"product" if is_product else "website"}">',
        '<meta property="og:site_name" content="Zante Beauty">',
        '<meta property="og:locale" content="en_ZA">',
        f'<meta property="og:title" content="{esc_attr(og_title)}">',
        f'<meta property="og:description" content="{esc_attr(desc)}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img_url}">',
        f'<meta property="og:image:secure_url" content="{img_url}">',
        '<meta property="og:image:type" content="image/jpeg">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="630">',
        f'<meta property="og:image:alt" content="{esc_attr(OG_ALT[img])}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc_attr(og_title)}">',
        f'<meta name="twitter:description" content="{esc_attr(desc)}">',
        f'<meta name="twitter:image" content="{img_url}">',
        '<link rel="apple-touch-icon" href="/assets/brand/apple-touch-icon.png">',
    ]
    org = {'@type': 'OnlineStore', '@id': SITE + '/#org', 'name': 'Zante Beauty', 'alternateName': 'Zante',
           'legalName': 'Zamasante Suppliers (Pty) Ltd', 'foundingDate': '2021',
           'description': 'South African online store for kinky straight Half Wigs and U-Part Wigs in 100% virgin human hair.',
           'url': SITE + '/', 'logo': SITE + '/assets/brand/png/zante-logo-primary.png', 'image': SITE + '/assets/img/og/og-home.jpg',
           'email': 'zantebeauty@outlook.com', 'telephone': '+27686954639',
           'areaServed': {'@type': 'Country', 'name': 'South Africa'},
           'contactPoint': {'@type': 'ContactPoint', 'contactType': 'customer service', 'telephone': '+27686954639',
                            'email': 'zantebeauty@outlook.com', 'areaServed': 'ZA', 'availableLanguage': ['English']},
           'hasMerchantReturnPolicy': RETURN_POLICY}
    if SOCIAL:
        org['sameAs'] = SOCIAL
    graph = [org, {'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': 'Zante Beauty', 'alternateName': 'Zante',
                   'inLanguage': 'en-ZA', 'publisher': {'@id': SITE + '/#org'}}]
    page = {'@type': PAGE_TYPE.get(out, 'WebPage'), '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
            'inLanguage': 'en-ZA', 'isPartOf': {'@id': SITE + '/#website'},
            'primaryImageOfPage': {'@type': 'ImageObject', 'url': img_url}}
    if out == 'index.html':
        page['about'] = {'@id': SITE + '/#org'}
    elif out in NAMES:
        page['breadcrumb'] = {'@id': url + '#breadcrumb'}
        graph.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE + '/'},
            {'@type': 'ListItem', 'position': 2, 'name': NAMES[out], 'item': url}]})
    if out == 'faqs.html':
        page['mainEntity'] = [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a, _g in app_faqs()[0]]
    if is_product:
        pid, name, group_id = PRODUCT_LD[out]
        prices = app_prices(pid)
        photos = re.findall(r'data-img="(n-[a-z0-9-]+)"', (SRC / out).read_text())
        images = [f'{SITE}/assets/img/{ph}.jpg' for ph in photos]
        tags += [f'<meta property="product:price:amount" content="{min(p for _l, p in prices)}">', '<meta property="product:price:currency" content="ZAR">']
        page['mainEntity'] = {'@id': url + '#product'}
        graph.append({
            '@type': 'ProductGroup', '@id': url + '#product', 'name': name, 'url': url, 'productGroupID': group_id,
            'description': page_text(out, 'pp-what') or desc, 'brand': {'@type': 'Brand', 'name': 'Zante Beauty'},
            'image': images, 'material': '100% virgin human hair', 'category': 'Wigs', 'variesBy': ['https://schema.org/size'],
            'hasVariant': [{
                '@type': 'Product', 'sku': f'{group_id}-{length}', 'name': f'{name}, {length} inch', 'size': f'{length} inch',
                'image': images[0], 'description': desc,
                'offers': {'@type': 'Offer', 'url': f'{url}?length={length}', 'priceCurrency': 'ZAR', 'price': str(price),
                           'availability': 'https://schema.org/InStock', 'itemCondition': 'https://schema.org/NewCondition',
                           'shippingDetails': SHIPPING, 'hasMerchantReturnPolicy': RETURN_POLICY, 'seller': {'@id': SITE + '/#org'}},
            } for length, price in prices],
        })
    graph.append(page)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
    tags.append(f'<script type="application/ld+json">{ld}</script>')
    return '\n'.join(tags)


def last_changed(src):
    """The date a page's content last changed: today if it has unsaved edits, else its last commit."""
    path = str(SRC / src)
    try:
        dirty = subprocess.run(['git', 'status', '--porcelain', '--', path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        if not dirty:
            d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', path], cwd=ROOT, capture_output=True, text=True).stdout.strip()
            if d:
                return d
    except OSError:
        pass
    return date.today().isoformat()


def write_sitemap():
    rows = []
    for out, (src, *_rest) in PAGES.items():
        if out in NOINDEX:
            continue
        html = (ROOT / out).read_text()
        photos = list(dict.fromkeys(re.findall(r'(?:src|href)="/?(assets/img/n-[a-z0-9-]+\.jpg)"', html)))[:20]
        imgs = ''.join(f'<image:image><image:loc>{SITE}/{ph}</image:loc></image:image>' for ph in photos)
        rows.append(f'  <url><loc>{SITE}{clean_path(out[:-5])}</loc><lastmod>{last_changed(src)}</lastmod>{imgs}</url>\n')
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                      'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + ''.join(rows) + '</urlset>\n')
    # Order and payment pages carry "noindex". Search engines must be allowed to read them to see it, so nothing is blocked here.
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')


def build():
    for out, (src, title, desc, active) in PAGES.items():
        body = (SRC / src).read_text()
        html = head(title, desc, out) + '\n' + header(active, out == 'index.html') + '<span id="top"></span>\n' + body + footer(out)
        html = html.replace('</title>', f'</title>\n<link rel="canonical" href="{SITE}{clean_path(out[:-5])}">', 1)
        html = html.replace('<meta name="robots" content="noindex, nofollow">',
                            '<meta name="robots" content="' + ('noindex, nofollow' if out in NOINDEX else 'index, follow, max-image-preview:large') + '">', 1)
        html = html.replace('\n<link rel="canonical"', '\n' + seo_block(out, title, desc) + '\n<link rel="canonical"', 1)
        if out == 'faqs.html':   # the answers in the HTML itself, not only built by JavaScript
            body, jump = faq_html()
            html = html.replace('<div id="faqGroups"></div>', f'<div id="faqGroups">{body}</div>', 1)
            html = html.replace('id="faqJump"></nav>', f'id="faqJump">{jump}</nav>', 1)
        html = clean_links(html)
        if out == '404.html':   # shown for any missing address, so it needs paths from the site root
            html = re.sub(r'(?<=["\s,(])assets/', '/assets/', html)
        (ROOT / out).write_text(html)
        print('wrote', out)
    write_sitemap()


if __name__ == '__main__':
    build()
