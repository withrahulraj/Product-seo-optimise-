# Free expert resources and how to use them

Everything here is free and public. Use only what opens without signing in to a third-party tool (the store's own Shopify admin, which the run already has access to, is fine). If a tool asks for a login or a paid plan, skip it and use the next one; never guess what it would have shown. Log every page with `scripts/worklog.py page`, and save source pages with `--snapshot`.

## 1. Live rules to refresh in phase P0 (every run)

| Source | Check | Why |
|---|---|---|
| Google Merchant Center product data specification — `https://support.google.com/merchants/answer/7052112` | Required / recommended attributes, title and description limits, apparel and variant rules | The live page beats this skill |
| Merchant Center image requirements — `https://support.google.com/merchants/answer/6324350` | Minimum size, overlays, watermarks, formats | Decides which images can go live |
| Rank Math product content tests — `https://rankmath.com/kb/content-analysis-tests-for-product-pages/` | Keyword placement, lengths, density, media count | The checklist in `seo-rank-math.md` comes from here |
| Shopify GraphQL Admin docs for `productSet`, `fileUpdate`, `publishablePublish` (shopify.dev) | Field names and limits in the current API version | Upload calls fail on renamed fields |
| Google Search Central: product structured data and title links (developers.google.com/search/docs) | What Google reads from a product page | Keeps titles and data consistent |

## 2. Keyword research (Step 2) without paid tools

| Method | How | What you learn |
|---|---|---|
| **Google autocomplete** | Type the product type + main attribute into Google for the target country | The phrasing buyers actually type; long-tail secondaries |
| **Google Shopping results** | Search the candidate focus keyword in the target country | Which words lead competitor titles; how crowded the keyword is |
| **"People also ask" and related searches** | Same results page | Buyer questions for the FAQ and description |
| **Google Trends** — `https://trends.google.com` | Compare 2–3 phrasings in the target country | Which phrasing has more interest; seasonality |
| **Marketplace search suggestions** (the country's Amazon, eBay) | Type the product type | Attribute words buyers add (size, material, use) |
| **Competitor product pages** (3+ ranking ones) | Open them, read title, first paragraph, specs, images | What to match and what they miss (your angle) |

Record the pages in `seo.keyword_sources` and `seo.serp_competitors` (gate G2).

## 3. Looking up missing data (Step 3)

| Source | Use for |
|---|---|
| The supplier listing's spec table, spec images, size chart and Q&A | First stop for every field |
| Reverse image search (Google Lens) on the main photo | Finds the factory listing and other sellers of the identical item |
| 1688 / Made-in-China / Alibaba factory listings | Manufacturer specs, model numbers, materials |
| Other suppliers of the identical item (CJ, Zendrop, AliExpress) | Second independent source for high confidence |
| Customer reviews and photos | Real colour, size, label photos (medium at most on their own) |
| Official guidance (gov.uk product safety, EU GPSR, CPSC) | Which marks or warnings a category needs; never invent a certificate |

## 4. Images (Step 7)

| Source | Use for |
|---|---|
| Supplier clean image pack / listing gallery | Main and variant images (the store may use them) |
| Factory original found by reverse image search | A clean copy without seller marks |
| Licence-free libraries (only with a licence page you opened) | Gallery and lifestyle only, never the main image |
| `scripts/prepare_images.py` (Pillow) | Square, resize, WebP, SEO file names |

## 5. Checking the result (Steps 8–9)

| Tool | Use for |
|---|---|
| Google Rich Results Test — `https://search.google.com/test/rich-results` | The live product page's structured data (price, availability) |
| Schema Markup Validator — `https://validator.schema.org` | Any schema warnings |
| PageSpeed Insights — `https://pagespeed.web.dev` | Image weight and LCP on the live page |
| The live product page itself, on mobile and desktop | Title, price, images, alt text, variants all as uploaded (log it: gate G7) |
