# Product SEO Optimizer

An agent skill that turns any AI agent into a **senior Shopify SEO and listing specialist**. It is agent #2 after [product-finder](https://github.com/withrahulraj/product-finder):

```
product-finder  ──►  product-seo-optimizer  ──►  your Shopify store (published live)
```

Give it a **products file** (product-finder's ~50 candidates across 4 categories) and a **Shopify store**. It first **selects the 20–25 products lowest-risk for Google Merchant Center** — hard stops (prohibited/restricted items, health claims, brand look-alikes, undocumented certificates) are set aside and the rest are risk-scored and balanced 5–7 per category. For every selected product it:

- **Uploads and publishes it live** in one pass (Shopify GraphQL Admin API: `productSet` + `publishablePublish` to every sales channel).
- **Fixes the variants**: one variant per real colour/size combination, a **unique SKU** for each (no more duplicate SKUs), and full attributes (material, dimensions…). Missing data is **looked up from other sources** (supplier spec sheets, factory listing, other sellers of the identical product) and recorded — never guessed.
- Fills every **Google Merchant Center** field the product's category and country need (brand, identifiers, Google + Shopify category, colour/size/gender/age group, dimensions, unit pricing…).
- Writes **fresh, unique copy** — its own angle, title and description, never a template.
- Applies **Rank Math-style on-page SEO**: focus keyword, SEO title, meta description, URL handle, keyword placement and density, subheadings, readability.
- Adds **bullet points, a specifications table, a feature guide and a size guide** where the product needs them.
- Makes every **image accurate and clean**: right product and variant, supplier watermarks/seller logos/badges removed **without changing the product**, square and sharp, **converted to WebP** for fast pages (Shopify and WordPress).
- Gives every image an **SEO file name**, a readable **image title** and real **alt text**.
- Validates everything with a checker script and hands back a short report.

**It runs end to end on its own.** Missing or conflicting specs are resolved from several sources and saved with a **confidence level** (high / medium / low) and the sources; low-confidence values never appear in the listing as facts. Missing images are found by searching the supplier pack, the factory original (reverse image search), other suppliers of the identical product and genuinely license-free sources. Only truly unresolvable items — no legally usable image after a full search, or a field with no evidence at all — are handled by two guardrails: a spec nobody can confirm is **left out** of the live listing (the product still publishes), and a product with **no legitimate image at all** is the one thing **held** back (draft, tagged `held`) for your photo. Both are listed in `pending.csv` with the reason and what was searched.

---

## How to use it

Point your agent at this repository and say:

> Read the skill in this repo (start with `SKILL.md`).
> Products: **products.json** (or the product-finder CSV)
> Store: **yourstore.myshopify.com**

Optional: `select count: 25` (default 22, always 20–25), `mode: update` (optimize products already in the store), `target country: GB`, `language: en-GB`, `store brand: YourBrand`, `publish: draft` (default is live), `woocommerce_rank_math: true` for a WooCommerce + Rank Math store.

Every run starts fresh: the agent ignores earlier runs and checks the store again.

### What the agent needs
Uploading needs **Shopify Admin access the agent already has** — a connected Shopify tool, or a custom app token with `read_products`, `write_products`, `read_files`, `write_files`, `read_publications`, `write_publications`. The skill defines the method and the exact fields; it never asks for passwords in chat. Without write access the agent still does all the work and hands back a Shopify import CSV.

Defaults: products **publish live** once they pass the pre-publish check; a product with no legitimate image is held as a draft; products already live are only overwritten after you say yes to the list; nothing is deleted; prices and stock are left alone.

## What you get back

| File | What it is |
|---|---|
| `selection.csv` | Every candidate: risk score, hard stop, selected or set aside, and why |
| `optimized.json` | The full optimized record per selected product (source of truth) |
| `image-rename-map.csv` | Every image: source, what was cleaned, old name → new name, title, alt text, size |
| `*.webp` | The prepared images (when processed locally) |
| `seo-report.md` | Focus keyword, SEO score, GMC status and upload result per product, plus what you still need to add |
| `pending.csv` | Held products (no legitimate image) and fields left out (no evidence), with reason and what was searched |
| `shopify-import.csv` | Only if nothing could be uploaded |

## Repository layout

```
product-seo-optimizer/
├── SKILL.md                           # The instructions the agent follows (start here)
├── references/
│   ├── shopify-upload.md              # Store discovery, productSet upload, images, metafields, read-back, CSV fallback
│   ├── gmc-risk-selection.md          # Picking the 20–25 lowest-risk products for Merchant Center
│   ├── gmc-fields.md                  # Merchant Center fields per category and country
│   ├── content-playbook.md            # Unique copy, titles, descriptions, bullets, specs, feature & size guides
│   ├── seo-rank-math.md               # Keyword research + Rank Math checklist (Shopify and WooCommerce)
│   ├── variants.md                    # Variants, unique SKUs, attributes, cross-checking missing data
│   ├── image-standard.md              # Accurate → clean → square → WebP → named images
│   ├── image-naming-alt.md            # File-name, image-title and alt-text convention
│   └── free-resources.md              # Free expert sources: live rules, keyword research, data lookups, checks
├── templates/
│   ├── optimized-listing.html         # Description layout
│   ├── seo-fields-checklist.md        # Per-product pass/fail sheet
│   ├── selection.csv                  # Candidate risk scores and selection decisions
│   ├── image-rename-map.csv           # Image source, cleaning, rename, title and alt-text log
│   └── pending.csv                    # Held products and left-out fields
├── examples/
│   └── optimized-product.example.json # Record format (example data)
├── scripts/
│   ├── worklog.py                     # Tamper-evident work journal: real timestamps, phase and product time floors, page snapshots
│   ├── worklog_profile.json           # This skill's phases and floors
│   ├── check_listing.py               # Validator: listing rules + research gates + journal (Python 3, no dependencies)
│   └── prepare_images.py              # Square + resize + WebP + rename (Python 3 + Pillow)
└── tests/
    └── run_test.py                    # Offline self-test: an honest run passes, edited / rushed / invented runs fail
```

## Preparing images yourself

After the images are checked and cleaned:

```bash
python3 -m pip install Pillow
python3 scripts/prepare_images.py --map image-rename-map.csv --src ./cleaned --out ./webp
```

It pads to a square, scales down (never up), saves WebP (quality 82; lossless for size charts) with the new SEO file names, keeps colour profiles and AI-generation tags, and writes the sizes back into the map.

**About image cleaning and sourcing:** the skill first searches for clean originals (supplier pack, factory listing, other suppliers of the identical product); it removes marks only from images the store may use (supplier images for the product you resell). License-free photos are used only for lifestyle/gallery shots, with the licence recorded. It never edits how the product looks, and it never strips watermarks from stock, brand or competitor photos — those are left out and flagged for your own photos.

## Running the checker yourself

```bash
python3 scripts/check_listing.py run/optimized.json --json findings.json   # reads run/worklog.jsonl and run/selection.csv
python3 tests/run_test.py                                                    # self-test of the gates
```

**Research and time gates.** The agent records its work in `run/worklog.jsonl` with `scripts/worklog.py` while it works: six phases in order, a work window of at least 5 minutes and 6 pages per product, every page it reads with the real time, and saved copies of the source pages. Lines are chained with SHA-256, so a journal typed afterwards or edited fails. The checker then refuses a product whose keyword sources, ranking competitor pages, looked-up sources, image source pages or live read-back aren't in the journal, whose quotes aren't on the saved source pages, or whose high-confidence values have fewer than 2 sources on 2 websites, and refuses the run if it was faster than its floor (about 3 hours for 22 products) or if `selection.csv` doesn't cover every candidate. These gates make a rushed or invented run fail loudly; they can't prove what an unsaved page said, which is why source pages must be saved.

It flags: selected products with a hard stop or high risk, a product marked ready without a legitimate main image, missing or inconsistent `listing_status` (ready / held) and `pending` entries, looked-up values without a confidence level or sources, low-confidence values shown in the listing, products with no images and no search log, license-free images used as the main image, duplicate or malformed SKUs, missing option values or variant images, vague option values ("as picture"), non-WebP images, images under 500/800 px, missing image titles, supplier-code file names, missing focus keyword in SEO title / meta description / handle / first 10% of the description / main image alt, keyword density outside 1–1.5% (fail above 2.5%), descriptions under 200 words, long paragraphs, field lengths (title 150, SEO title 60, meta 120–160, handle 60), GMC basics (brand, GTIN/MPN/identifier_exists, category, variant SKU/price), image file names and alt text, and — across products — duplicate focus keywords, handles, image names and look-alike descriptions.

## After a run

- Check `seo-report.md`: live URLs, held products and left-out fields.
- Add your own photo to any held product (filter by the `held` tag) and it can go live.
- Make sure your store has contact details, refund and shipping policies, and reviews enabled.
