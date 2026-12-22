# SEO playbook for small websites and online stores

A step-by-step method to get a website found on Google and other search engines, and to turn searches into clicks.
It is written so that you can reuse it on any website. Zante Beauty (zantebeauty.co.za) is the worked example at the end.

**How to use it with Claude:** copy this file into the other website's repository (for example as `docs/SEO-PLAYBOOK.md`) and say:

> Read docs/SEO-PLAYBOOK.md. Check this site against every step, list what is missing in order of impact, fix what you can in the code, test it, and give me a short list of the steps that only I can do.

The method follows Google's own guidance: the SEO Starter Guide, Search Essentials and the structured data guidelines on developers.google.com/search.

---

## The core idea

Five things decide whether a small site gets clicks from search, in this order:

1. **Search engines must know the site exists.** A new site is often not listed at all. Until it is, nothing else on this list helps. Fix: Search Console, Bing Webmaster Tools and a sitemap (step 1).
2. **Each page must say clearly what it offers, in the words customers type,** in visible text that loads without JavaScript (steps 3 to 5).
3. **Product data must be in the page** (structured data) so the products can show in Google Shopping and with prices in the results (step 6).
4. **Pages must load fast on phones** (step 7).
5. **Other places must point to the site:** social profiles, directories, partners, marketplaces and Google Merchant Center (step 9).

Most of the traffic for a new small brand comes from points 1, 3 and 5. Points 2 and 4 decide how well it converts and ranks once it is listed.

---

## Order of work

| # | Step | Who | Time | Impact |
|---|------|-----|------|--------|
| 1 | Get the site listed: Search Console, Bing, sitemap | Owner (15 min) + developer | 1 hour | Critical for new sites |
| 2 | Technical foundation: canonical, robots, sitemap, noindex, HTTPS | Developer | 1 to 2 hours | High |
| 3 | Find the words customers use | Owner + developer | 1 hour | High |
| 4 | Titles and descriptions | Developer | 1 hour | High (clicks) |
| 5 | Page content, links and photo descriptions | Developer + owner approval | 2 to 4 hours | High |
| 6 | Structured data (products, store, breadcrumbs, FAQ) | Developer | 2 to 3 hours | High for shops |
| 7 | Speed on phones | Developer | 2 to 4 hours | Medium to high |
| 8 | Share previews (WhatsApp, Facebook, X) | Developer | 30 min | Medium (social clicks) |
| 9 | Off-site: Merchant Center, profiles, links, reviews, content | Owner | Ongoing | Very high over time |
| 10 | Measure and improve every month | Owner | 30 min a month | Keeps it growing |

---

## Step 1. Make sure search engines can find the site

**Check first.** Search Google for `site:yourdomain.co.za`. If no results show, the site is not listed yet. Also search for the brand name in quotes.

**Google Search Console** (search.google.com/search-console), free:

1. Add the site as a **Domain property** (verifies with a DNS TXT record at the domain host, and covers www and non-www, http and https). If you cannot edit DNS, use a **URL-prefix property** with the **HTML tag** method. Paste the code into the site's head (in this repo: `GOOGLE_SITE_VERIFICATION` in `tools/build.py`), deploy, then click Verify.
2. **Sitemaps:** submit `https://yourdomain/sitemap.xml`.
3. **URL Inspection:** inspect the home page and the main product pages, then click **Request indexing** for each. You can do this a few times a day.
4. Come back after 3 to 7 days. Check **Pages** (what is indexed and why other pages are not) and **Performance** (searches, clicks, positions).

**Bing Webmaster Tools** (bing.com/webmasters), free: sign in and choose **Import from Google Search Console**. Bing also feeds DuckDuckGo, Yahoo, Ecosia, Microsoft Copilot and ChatGPT search. If you do not import, verify with the HTML tag (`BING_SITE_VERIFICATION` in `tools/build.py`) and submit the sitemap.

**Common reasons a site stays invisible:**

- A `noindex` tag left over from development (check every public page's `<meta name="robots">`).
- `robots.txt` that says `Disallow: /`.
- A canonical link that points to another domain or to a test URL.
- Important text that only appears after JavaScript runs.
- A missing page that returns status 200 instead of 404 ("soft 404").
- No links to the site from anywhere, and no sitemap submitted.

---

## Step 2. Technical foundation

Check each item. "How to check" gives a quick test.

| Item | Rule | How to check |
|------|------|--------------|
| One address per page | Each page has one URL. Internal links all use it. Add `<link rel="canonical" href="https://full/url">` with the full address. | View source. Search the HTML for links to `.html` variants or `http://`. |
| HTTPS | Every page on https, with HTTPS enforced (GitHub Pages: Settings, Pages, Enforce HTTPS). | Open `http://yourdomain`. It must move to https. |
| www and non-www | One of them redirects to the other. | Open both. |
| Robots meta | Public pages: `index, follow, max-image-preview:large`. Order, payment, test and 404 pages: `noindex, nofollow`. | View source on each page type. |
| robots.txt | Short. Do **not** block pages that carry `noindex`, or Google cannot see the tag. Add the sitemap line. | Open `/robots.txt`. |
| Sitemap | Only indexable pages. Real `lastmod` dates (the date the content changed, not today's date on every build). Photo entries (`image:image`) help Google Images. | Open `/sitemap.xml`. Search Console, Sitemaps report. |
| Language | `<html lang="en-ZA">` (your language and country), `og:locale` the same. | View source. |
| 404 page | Returns status 404 and has `noindex`. | Open a made-up URL and check the status in the browser's network tools. |
| Mobile | `<meta name="viewport" content="width=device-width, initial-scale=1">`. Text readable, buttons large enough. | Lighthouse, or open the site on a phone. |
| No splash for search visitors | An intro animation, pop-up or cookie wall that covers the page delays and annoys visitors who come from search. Skip it when the visitor comes from another site. | Open the site from a Google result. |

---

## Step 3. Find the words customers use

You do not need paid tools to start.

1. **Google autocomplete:** type the start of a search ("kinky straight", "u part wig", "half wig") and note the suggestions.
2. **"People also ask" and "Related searches"** at the bottom of the results page.
3. **Competitors:** look at the product titles of local and international competitors and marketplaces (Takealot, Amazon and others) for the same product.
4. **Your customers:** the words they use on WhatsApp, Instagram and in reviews.
5. **Search Console, Performance, Queries,** after 2 to 4 weeks: the real searches that showed your pages.

**Make a keyword map:** one main phrase per page, plus 2 or 3 supporting phrases. Do not target the same main phrase on two pages.

| Page | Main phrase | Supporting phrases |
|------|-------------|--------------------|
| Home | brand category + country ("kinky straight wigs South Africa") | the two product names, "human hair wigs" |
| Product | product type + key feature ("kinky straight half wig") | "glueless", "100% human hair", lengths, price |
| Guide | the comparison people search ("half wig vs U-part wig") | "which wig suits me", care, styling |
| FAQ | "[product] FAQs" | delivery, returns, care questions |

Use the words naturally. Never repeat them to stuff a page.

---

## Step 4. Titles and descriptions

The title and the description are the search result itself. They decide whether people click.

**Title (`<title>`):**

- Unique on every page. About **50 to 60 characters** (Google cuts longer titles).
- Main phrase first, brand last: `Main phrase, key benefit | Brand`.
- Accurate. A title that promises something the page does not have loses clicks and trust.

**Description (`<meta name="description">`):**

- Unique on every page. About **140 to 160 characters**.
- What it is + the strongest proof or benefit + price, location or delivery + a reason to click.
- Google sometimes uses page text instead. A clear first paragraph helps too.

**Templates:**

| Page type | Title | Description |
|-----------|-------|-------------|
| Home | `Main category 1 & Main category 2, Country \| Brand` | `What you sell in what material/quality. Two or three key benefits. From R price, delivered across Country.` |
| Product | `Product type, key feature, material \| Brand` | `The Brand Product: what it is and who it is for. Sizes, from R price.` |
| Shop or category | `Shop category online \| Brand` | `Shop product A and product B: key facts. How to pay. Delivery area.` |
| Guide | `A vs B: Which Is Right for You? \| Brand` | `The question, then what the guide covers in one sentence.` |
| FAQ | `Topic FAQs: subtopic, subtopic and subtopic \| Brand` | `Answers about: the main topics, separated by commas.` |
| About | `Our Story: the one-line story \| Brand` | `When and why the brand started, and what makes it different.` |
| Policy | `Privacy Policy (law name) \| Brand` | `What the policy covers, in one sentence.` |

Write `&` only in titles. In HTML attributes (descriptions, Open Graph tags) escape it as `&amp;`, or use "and".

---

## Step 5. Page content

**Headings.** One `<h1>` per page. A brand slogan as the h1 is fine. Then put the main phrase in visible text near the top: a small label above the heading, or the first sentence.

**A short summary on the home page.** 80 to 200 words that say plainly what you sell, for whom, the key facts (material, sizes, delivery area) and link to the main pages with descriptive link text. It helps new visitors and search engines equally.

**Product pages need:** what it is, who it is for, key facts (material, sizes, colours, care), price per option, delivery options and times, returns, and links to the guide and the FAQ. A small label above the product name with the product type ("Kinky straight human hair half wig").

**Text must be in the HTML.** Search engines read the HTML first. Content that only appears after JavaScript runs (FAQ answers, reviews, product details) is read late or not at all by some search engines and by AI search tools. Write it into the page when you build it. Turn JavaScript off in the browser and check that the important text is still there.

**Internal links.**

- Use link text that says where the link goes ("our Half Wig vs U-Part Wig guide"), not "click here".
- Every important page should be at most 2 clicks from the home page.
- Show a breadcrumb on product pages (Home / Product).

**Photos.**

- **Alt text:** describe what the photo shows and name the product when it is in the photo. Example: `Kinky straight Half Wig, front view, styled with a headband`. Decorative images get `alt=""`.
- Put photos near the text about them.
- Give new photo files descriptive names (`kinky-straight-half-wig-front.jpg`). Do not rename existing files unless you also update every reference.
- Set `width` and `height` on every image, so the page does not jump while it loads.

**Trust.** Real contact details (WhatsApp, email), company registration, delivery, returns and privacy pages, real reviews. Google says E-E-A-T is not a ranking factor, but trust affects whether people click and buy.

---

## Step 6. Structured data (JSON-LD)

Structured data tells search engines exactly what a page offers. For shops it is what makes products eligible for **Google Shopping free listings** and for results with a price, delivery cost and return window.

**Rules:**

- Use JSON-LD in a `<script type="application/ld+json">` block, **written into the HTML when the page is built**. Google warns that Product data added by JavaScript is crawled less often and less reliably.
- The data must match what visitors can see on the page (prices, questions, delivery costs). Never describe things that are not on the page.
- Put everything in one `@graph` and connect the parts with `@id`.
- Test every page type with the **Rich Results Test** (search.google.com/test/rich-results) and the **Schema Markup Validator** (validator.schema.org). After launch, check **Search Console, Enhancements** (Products, Merchant listings, Breadcrumbs).

**Store (every page).** Use `OnlineStore` for a shop with no public premises, `Organization` otherwise. The return policy here applies to the whole store.

```json
{
  "@type": "OnlineStore", "@id": "https://example.co.za/#org",
  "name": "Brand", "alternateName": "Short name", "legalName": "Company (Pty) Ltd", "foundingDate": "2021",
  "description": "What the store sells, in one sentence.",
  "url": "https://example.co.za/", "logo": "https://example.co.za/logo.png", "image": "https://example.co.za/share.jpg",
  "email": "hello@example.co.za", "telephone": "+27...",
  "areaServed": {"@type": "Country", "name": "South Africa"},
  "contactPoint": {"@type": "ContactPoint", "contactType": "customer service", "telephone": "+27...", "email": "hello@example.co.za"},
  "sameAs": ["https://www.instagram.com/brand", "https://www.tiktok.com/@brand"],
  "hasMerchantReturnPolicy": {"@id": "see the return policy block below"}
}
```

**Website and page (every page).**

```json
{"@type": "WebSite", "@id": "https://example.co.za/#website", "url": "https://example.co.za/", "name": "Brand", "inLanguage": "en-ZA", "publisher": {"@id": "https://example.co.za/#org"}}
{"@type": "WebPage", "@id": "https://example.co.za/page#webpage", "url": "https://example.co.za/page", "name": "Page title", "description": "Meta description",
 "isPartOf": {"@id": "https://example.co.za/#website"}, "breadcrumb": {"@id": "https://example.co.za/page#breadcrumb"}}
```

Use `AboutPage` for the story page, `FAQPage` for the FAQ page and `CollectionPage` for a shop page instead of `WebPage`.

**Breadcrumbs (every page except home).**

```json
{"@type": "BreadcrumbList", "@id": "https://example.co.za/page#breadcrumb", "itemListElement": [
  {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://example.co.za/"},
  {"@type": "ListItem", "position": 2, "name": "Page name", "item": "https://example.co.za/page"}]}
```

**Product with options (sizes, lengths, colours).** Use a `ProductGroup` with one `Product` per option, each with its own price. Google Shopping needs a single price per offer (`AggregateOffer` with a price range is not enough). Give each option its own URL with a parameter (`?length=18`) that opens the page with that option chosen. The canonical link stays the plain page URL.

```json
{
  "@type": "ProductGroup", "@id": "https://example.co.za/product#product",
  "name": "Product name", "url": "https://example.co.za/product", "productGroupID": "SKU-BASE",
  "description": "The visible product description.", "brand": {"@type": "Brand", "name": "Brand"},
  "image": ["https://example.co.za/img/1.jpg", "https://example.co.za/img/2.jpg"],
  "variesBy": ["https://schema.org/size"],
  "hasVariant": [{
    "@type": "Product", "sku": "SKU-BASE-10", "name": "Product name, 10 inch", "size": "10 inch",
    "image": "https://example.co.za/img/1.jpg",
    "offers": {
      "@type": "Offer", "url": "https://example.co.za/product?length=10",
      "price": "2900", "priceCurrency": "ZAR",
      "availability": "https://schema.org/InStock", "itemCondition": "https://schema.org/NewCondition",
      "shippingDetails": [{
        "@type": "OfferShippingDetails",
        "shippingRate": {"@type": "MonetaryAmount", "value": 90, "currency": "ZAR"},
        "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "ZA"},
        "deliveryTime": {"@type": "ShippingDeliveryTime",
          "handlingTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY"},
          "transitTime": {"@type": "QuantitativeValue", "minValue": 1, "maxValue": 3, "unitCode": "DAY"}}
      }],
      "hasMerchantReturnPolicy": {
        "@type": "MerchantReturnPolicy", "applicableCountry": "ZA", "returnPolicyCountry": "ZA",
        "returnPolicyCategory": "https://schema.org/MerchantReturnFiniteReturnWindow", "merchantReturnDays": 7,
        "returnMethod": "https://schema.org/ReturnByMail", "returnFees": "https://schema.org/ReturnFeesCustomerResponsibility",
        "merchantReturnLink": "https://example.co.za/terms#returns"
      }
    }
  }]
}
```

- A product with no options: one `Product` with one `Offer`, the same fields.
- Made to order or pre-order: show the real waiting time in `handlingTime`. Use `PreOrder` or `BackOrder` only if that is what the page says.
- No barcode (GTIN) for your own brand is fine. Use `sku` and `brand`.

**FAQ page.** Mark up the questions and answers exactly as they appear on the page. Google shows FAQ rich results only for government and health sites since 2023, but Bing and AI search tools still read the markup, and it costs nothing.

```json
{"@type": "FAQPage", "mainEntity": [
  {"@type": "Question", "name": "The question, as on the page?", "acceptedAnswer": {"@type": "Answer", "text": "The answer, as on the page."}}]}
```

**Reviews and stars.** Add `review` or `aggregateRating` to a product only when real customer reviews of that product show on that product page. Google ignores star ratings that a business gives itself. Never invent reviews.

**Local business.** Use `LocalBusiness` with an address only if you have a real public address where customers visit.

---

## Step 7. Speed on phones

Google's Core Web Vitals targets: **Largest Contentful Paint (LCP) under 2.5 seconds**, **Interaction to Next Paint under 200 ms**, **Cumulative Layout Shift under 0.1**. Measure the live site with **PageSpeed Insights** (pagespeed.web.dev) and Search Console's Core Web Vitals report.

Fixes in order of value:

1. **Right-size photos.** Make WebP versions at 360, 600 and 1000 pixels wide and use `srcset` with a correct `sizes` value, so phones download the small file:
   `<source type="image/webp" srcset="a-360.webp 360w, a-600.webp 600w, a-1000.webp 1000w" sizes="(max-width: 760px) 46vw, 530px">`
   Thumbnails use the 360 version directly.
2. **Load the main photo early.** In the head of the page:
   `<link rel="preload" as="image" type="image/webp" fetchpriority="high" imagesrcset="(same as the img srcset)" imagesizes="(same sizes)">`
   and `fetchpriority="high"` on that image. All photos further down get `loading="lazy"`.
3. **Host the fonts yourself.** Download the WOFF2 files (Latin and Latin Extended only), add `@font-face` rules with `font-display: swap` in the head, and preload the 1 or 2 fonts used above the fold. This removes two outside connections and stops sending visitors' IP addresses to a font service (update the privacy policy).
4. **No splash screen for search visitors.** Skip intros and pop-ups when the visitor arrives from another site.
5. **Scripts last.** Load JavaScript at the end of the body or with `defer`. Do not load what a page does not use.
6. **Compression and caching.** Most hosts (GitHub Pages, Netlify, Cloudflare) compress HTML, CSS and JS automatically. Test with compression on, or the results look worse than the real site.

To measure locally: `npm install lighthouse`, serve the site with gzip, then run
`CHROME_PATH=/path/to/chrome npx lighthouse http://localhost:PORT/ --only-categories=performance,seo --chrome-flags="--headless=new --no-sandbox"`.

---

## Step 8. Share previews

When someone shares a link on WhatsApp, Facebook or X, these tags decide the picture and text:

- `og:title`, `og:description`, `og:url`, `og:type`, `og:site_name`, `og:locale`
- `og:image` at **1200 x 630 pixels**, JPEG, under 300 KB, with `og:image:width`, `og:image:height` and `og:image:alt`
- `twitter:card` = `summary_large_image`, plus `twitter:title`, `twitter:description`, `twitter:image`

Make a share image for the home page and each main product. Test with the Facebook Sharing Debugger and by sending the link to yourself on WhatsApp.

---

## Step 9. Off-site work (where most new visitors come from)

1. **Google Merchant Center** (merchants.google.com), free. Add the store, verify the website, set **shipping** and **returns** for your country, then let Google read the products from the structured data (or upload a product feed). Products can then show for free in the **Shopping** tab, Google Images and Google Lens. For a product store this is often the biggest single source of new visitors. It needs visible prices, contact details, a return policy and secure checkout.
2. **Google Business Profile.** Only for businesses that meet customers in person or have a place where customers collect orders. Online-only stores are not eligible. Do not create a profile with a fake address.
3. **Social profiles.** Put the website link in every bio (Instagram, TikTok, Facebook, Pinterest, WhatsApp Business catalogue). Use the same brand name and logo everywhere. Add the profile URLs to the store's `sameAs`, and link to them from the site's footer.
4. **Links from other sites.** Local business directories, suppliers, collaborators, beauty bloggers, stylists and influencers you work with, local press and podcasts. One relevant link from a real local site is worth more than many weak ones. Never buy links.
5. **Reviews.** Ask every customer for a review after delivery. Show real reviews on the product pages. Later, add Google's customer reviews programme through Merchant Center.
6. **Content that answers real questions.** One or two helpful guides a month, each answering one question that people search for (how to choose, how to install, how to care, comparisons). Link each guide to the matching product page. Short videos (Reels, TikTok, YouTube Shorts) of the same topics, with the website in the caption, bring brand searches.
7. **Marketplaces** (for example Takealot) put the products in front of people who search there, and the brand name in front of Google.
8. **Offline.** Website address and a QR code on packaging, inserts, business cards and receipts.

---

## Step 10. Measure and improve every month

In **Search Console**:

- **Performance, Queries:** the searches that show your pages. For a page with many impressions but few clicks, improve its title and description. For a query you rank 8 to 20 for, add a section or a guide that answers it better.
- **Pages:** fix pages that are not indexed for a reason you did not choose.
- **Enhancements and Shopping:** fix errors in product data and merchant listings.
- **Core Web Vitals:** fix slow page groups.

**Expect:** listing within days to a few weeks after Search Console. Positions build over 2 to 6 months, faster with links, reviews and content.

---

## Do not

- Do not use the `keywords` meta tag (Google ignores it).
- Do not repeat keywords unnaturally, or hide text for search engines.
- Do not add structured data for things that are not on the page, or invent reviews or ratings.
- Do not buy links or join link schemes.
- Do not copy competitors' text.
- Do not block CSS, JavaScript or photos in robots.txt.
- Do not make many near-identical pages for each town or keyword.

---

## Tools in this repository

These work for any static site built the same way (pages in `src/pages`, built by a Python script).

| File | What it does |
|------|--------------|
| `tools/build.py` | Builds every page. SEO settings at the top: `PAGES` (title and description per page), `GOOGLE_SITE_VERIFICATION`, `BING_SITE_VERIFICATION`, `SOCIAL` (profile URLs), `PRELOAD` (main photo per page). It also writes the structured data, the FAQ answers into the FAQ page, `sitemap.xml` (real change dates, photos) and `robots.txt`. |
| `tools/seo_check.py` | Checks every built page: title and description length, one h1, alt text, missing files, broken links and anchors, structured data, FAQ questions visible, sitemap entries. Run `python3 tools/seo_check.py`. |
| `tools/deploy.sh` | Publishes the built site to the `gh-pages` branch. |

---

## Appendix: Zante Beauty, worked example (December 2026)

**What we found.** No search engine listed zantebeauty.co.za, not even for its own name. The home page main photo took 5.3 s on a slow phone connection (3.7 s with compression). A 3-second logo intro played for search visitors. The FAQ answers were built only by JavaScript. Product data had a price range only, which Google Shopping cannot use. Fonts came from Google's servers.

**What we changed.**

- Titles and descriptions for every page, main phrase first. Example: `Kinky Straight Half Wig, Glueless 100% Human Hair | Zante Beauty`.
- A short home page section about the two wigs, with descriptive links to the products, the guide, delivery and the FAQ.
- Product pages: a keyword label above the name, photo descriptions that name the wig, links that open a chosen length (`/half-wig?length=18`).
- FAQ answers written into the HTML (17 answers readable without JavaScript).
- Structured data: OnlineStore with the 7-day return policy, WebSite, WebPage, breadcrumbs, FAQPage, and a ProductGroup per wig with 7 lengths, each with its price, Aramex and PAXI delivery cost and time, and the return policy.
- Sitemap with real change dates and 42 photos. robots.txt no longer blocks the noindex order pages.
- Speed: 45 photos in a 360-pixel version for phones, the main photo preloaded, fonts hosted on the site, no intro for visitors from other sites.

**Results (Lighthouse, mobile, with compression, before and after):**

| Page | Speed score | Main photo shows | First content | Data downloaded |
|------|-------------|------------------|---------------|-----------------|
| Home | 84 to 93 | 3.7 s to 2.8 s | 3.0 s to 1.4 s | 604 KB to 405 KB |
| Half Wig | 85 to 88 | 3.7 s to 3.4 s | 1.4 s to 1.4 s | 544 KB to 420 KB |
| FAQs | 90 to 94 | 3.1 s to 2.6 s | 1.5 s to 1.6 s | 312 KB to 268 KB |

Lighthouse SEO, accessibility and best practices scores stayed at 96 to 100.

**Words used.** kinky straight wig, kinky straight half wig, kinky straight U-part wig, glueless, 100% (virgin) human hair, half wig vs U-part wig, wigs South Africa, plus the city names where we deliver.

**Owner steps still to do.** Search Console (verify, submit the sitemap, request indexing), Bing import, Merchant Center, social links in the footer and `sameAs`, reviews on the product pages, and the first guides.
