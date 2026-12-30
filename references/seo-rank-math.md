# On-page SEO the Rank Math way — for Shopify and WooCommerce

Rank Math is a WordPress SEO plugin. Its content-analysis tests for product pages are a solid checklist for any product page, so this skill applies them to Shopify listings too, and fills Rank Math's own fields when the store is WooCommerce + Rank Math.

Source for the product tests: rankmath.com/kb/content-analysis-tests-for-product-pages/ (checked 2026-12-29). Re-check if a threshold matters.

---

## 1. One focus keyword per product

- The exact phrase a buyer in the target country types to buy this item. Commercial intent ("oak laminate flooring 12mm", not "what is laminate").
- 2–5 words, country spelling, singular/plural as searched.
- Unique across the run and across products already in the store. Siblings get more specific keywords ("grey oak laminate flooring" vs "natural oak laminate flooring").
- 2–4 secondary keywords: attribute and long-tail variants ("water resistant laminate", "laminate flooring for kitchen").

## 2. How to find the keyword

1. Start from the product type + the top attribute buyers filter by.
2. Check what Google suggests (autocomplete, "People also ask", related searches) for the target country.
3. Look at the top 3–5 shopping results and competitor product pages: which words recur in their titles?
4. Check marketplace search suggestions (Amazon for that country) for buyer wording.
5. If a keyword tool is available (Search Console of the store, Keyword Planner, Ahrefs/Semrush), prefer the phrase with real volume and low competition that still exactly describes the product.
6. Record keyword, secondaries and where you saw them in `seo.keyword_evidence`, and the pages themselves in `seo.keyword_sources` (3+ entries `{url, what, checked_at}`, at least one Google page: autocomplete search, Trends or Shopping in the target country). Log each page in the journal when you open it.
7. **Read the competition before you write.** Open 3+ product pages that rank (organic or Shopping) for the focus keyword, on at least 2 websites, and record them in `seo.serp_competitors` (`{url, note, checked_at}`): what their title, description, images and specs do well, and what they miss. Your listing must answer what they miss (size guide, care, coverage maths, clearer specs). `check_listing.py` fails a product without these pages, or with pages the journal never recorded.

## 3. The checklist (Rank Math product tests, adapted)

### Basic SEO (all must pass)
| Test | Rule | Shopify field |
|---|---|---|
| Focus keyword in SEO title | present | `seo.title` |
| Focus keyword in meta description | present, once | `seo.description` |
| Focus keyword in URL | present in handle | `handle` |
| Focus keyword at the beginning of the content | within the first 10% of the description (best: first sentence) | `descriptionHtml` |
| Focus keyword in content | present; secondary keywords each at least once | `descriptionHtml` |
| Content length | ≥200 words | `descriptionHtml` |
| Product schema | Shopify themes output Product structured data; Rank Math does it for WooCommerce. Report if the theme lacks it. | theme |

### Additional
| Test | Rule |
|---|---|
| Focus keyword in image alt | at least one image (the main one) |
| Keyword density | 1–1.5% for the focus keyword; warning above 2.5% |
| URL length | ≤75 characters → keep the handle ≤60 |
| Customer reviews | reviews enabled (Shopify: a reviews app; WooCommerce: "Enable reviews") — report if missing |
| Internal link | one link to the collection or a related product (good practice) |

### Title readability
| Test | Rule |
|---|---|
| Focus keyword at the start of the SEO title | within the first 50% |
| Power or sentiment word | one natural word where it fits ("durable", "easy-fit", "cosy", "proven") — never hype |
| Length | ≤60 characters so Google shows it whole |

### Content readability
| Test | Rule |
|---|---|
| Short paragraphs | ≤3 sentences, ≤~60 words |
| Subheadings | an H2/H3 every ~150 words; focus keyword in at least one |
| Media count | ≥4 images/videos where available |

## 4. Field formulas

- **SEO title** (≤60): `Focus Keyword – Key Benefit | Brand` or `Focus Keyword + Spec | Brand`. Example: `12mm Oak Laminate Flooring – Water Resistant | All Floorever` (60).
- **Meta description** (120–160): keyword + concrete benefit + proof + soft call to action. Example: `12mm oak laminate flooring in natural oak with an AC4 wear rating and 72-hour water resistance. Click-fit planks, 1.48 m² per pack, easy to lay.` (144) Mention samples, delivery or returns only if the store actually offers them.
- **Handle** (≤60): keyword, lower case, hyphens, stop words removed only if it still reads: `12mm-oak-laminate-flooring-natural`.
- **Tags**: product type, key attributes, collection names — not a keyword dump.

## 5. Scoring

Use `templates/seo-fields-checklist.md`. A listing is ready when every Basic SEO line passes, no FAIL from `scripts/check_listing.py`, and overall ≥90%.

## 6. WooCommerce + Rank Math fields

When the target is WooCommerce with Rank Math, also fill (post meta; verify the keys on the store before writing — read one existing product's meta first):

| Rank Math field | Meta key |
|---|---|
| Focus keyword(s) | `rank_math_focus_keyword` (comma-separated; first = primary) |
| SEO title | `rank_math_title` |
| Meta description | `rank_math_description` |

Slug = the WooCommerce product slug. Image alt = the attachment's alt text (`_wp_attachment_image_alt`). In a WooCommerce CSV import these can go in `meta:` columns (e.g. `meta:rank_math_focus_keyword`). Short description = the bullets.
