# Product SEO Optimizer

An agent skill that turns any AI agent into a **senior Shopify SEO and listing specialist**. It is agent #2 after [product-finder](https://github.com/withrahulraj/product-finder):

```
product-finder  ──►  product-seo-optimizer  ──►  your Shopify store (drafts)
```

Give it a **products file** and a **Shopify store**. For every product it:

- **Uploads** it to the store as a **draft** (Shopify GraphQL Admin API, `productSet`).
- Fills every **Google Merchant Center** field the product's category and country need (brand, identifiers, Google + Shopify category, colour/size/gender/age group, dimensions, unit pricing…).
- Writes **fresh, unique copy** — its own angle, title and description, never a template.
- Applies **Rank Math-style on-page SEO**: focus keyword, SEO title, meta description, URL handle, keyword placement and density, subheadings, readability.
- Adds **bullet points, a specifications table, a feature guide and a size guide** where the product needs them.
- **Renames every image** to a descriptive, keyword-based, hyphenated file name and writes real **alt text**.
- Validates everything with a checker script and hands back a short report.

---

## How to use it

Point your agent at this repository and say:

> Read the skill in this repo (start with `SKILL.md`).
> Products: **products.json** (or the product-finder CSV)
> Store: **yourstore.myshopify.com**

Optional: `mode: update` (optimize products already in the store), `target country: GB`, `language: en-GB`, `store brand: YourBrand`, `publish: live` (default is draft), `woocommerce_rank_math: true` for a WooCommerce + Rank Math store.

Every run starts fresh: the agent ignores earlier runs and checks the store again.

### What the agent needs
Uploading needs **Shopify Admin access the agent already has** — a connected Shopify tool, or a custom app token with `read_products`, `write_products`, `read_files`, `write_files`. The skill defines the method and the exact fields; it never asks for passwords in chat. Without write access the agent still does all the work and hands back a Shopify import CSV.

Safety defaults: products go in as **drafts**; existing products are only changed after you say yes to the list; nothing is deleted; prices and stock are left alone.

## What you get back

| File | What it is |
|---|---|
| `optimized.json` | The full optimized record per product (source of truth) |
| `image-rename-map.csv` | Every image: old name → new name → alt text |
| `seo-report.md` | Focus keyword, SEO score, GMC status and upload result per product, plus what you still need to add |
| `shopify-import.csv` | Only if nothing could be uploaded |

## Repository layout

```
product-seo-optimizer/
├── SKILL.md                           # The instructions the agent follows (start here)
├── references/
│   ├── shopify-upload.md              # Store discovery, productSet upload, images, metafields, read-back, CSV fallback
│   ├── gmc-fields.md                  # Merchant Center fields per category and country
│   ├── content-playbook.md            # Unique copy, titles, descriptions, bullets, specs, feature & size guides
│   ├── seo-rank-math.md               # Keyword research + Rank Math checklist (Shopify and WooCommerce)
│   └── image-naming-alt.md            # File-name and alt-text convention
├── templates/
│   ├── optimized-listing.html         # Description layout
│   ├── seo-fields-checklist.md        # Per-product pass/fail sheet
│   └── image-rename-map.csv           # Image rename + alt-text log
├── examples/
│   └── optimized-product.example.json # Record format (example data)
└── scripts/
    └── check_listing.py               # Validator (Python 3, no dependencies)
```

## Running the checker yourself

```bash
python3 scripts/check_listing.py optimized.json --json findings.json
```

It flags: missing focus keyword in SEO title / meta description / handle / first 10% of the description / main image alt, keyword density outside 1–1.5% (fail above 2.5%), descriptions under 200 words, long paragraphs, field lengths (title 150, SEO title 60, meta 120–160, handle 60), GMC basics (brand, GTIN/MPN/identifier_exists, category, variant SKU/price), image file names and alt text, and — across products — duplicate focus keywords, handles, image names and look-alike descriptions.

## Before you publish

- Review the drafts in Shopify → Products.
- Add anything listed under "owner must add" in `seo-report.md` (GTINs you own, missing specs, your own photos).
- Make sure your store has contact details, refund and shipping policies, and reviews enabled.
