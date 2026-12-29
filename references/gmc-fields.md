# Google Merchant Center fields — what to fill, per category and country

Summary of Google's Product data specification (support.google.com/merchants/answer/7052112). Re-check the live spec when a rule decides something. Where each field lives in Shopify: `shopify-upload.md` §6.

Fill only real values from the source record. A field you cannot fill truthfully stays empty and goes in `gmc_audit.missing` and the report.

---

## 1. Every product

| Attribute | Rule |
|---|---|
| `id` | Unique, stable. Use the variant SKU. |
| `title` | ≤150 characters. Most important words in the first ~70. Must match the product on the page. No promo text ("free shipping", "sale", "best"), no ALL CAPS, no emojis, no keyword lists. |
| `description` | ≤5,000 characters plain text (Shopify strips HTML). Only the product. No prices, shipping info, links, store or competitor names, promo text. |
| `link` | The product page (handle). Must load, no login, same price and availability as the feed. |
| `image_link` | Main image: real product, no watermark, logo overlay, added text, border or placeholder. Apparel ≥250×250 px, others ≥100×100; aim for ≥800×800. |
| `additional_image_link` | Up to 10 more images (lifestyle, details, scale). |
| `availability` | `in_stock`, `out_of_stock`, `preorder` (+ `availability_date`), `backorder`. |
| `price` | With currency. Tax-inclusive except US and CA. Must equal the page price. |
| `condition` | `new` (required for used/refurbished; send `new` anyway). |
| `brand` | Required for new products: the store's brand. Never "Generic", "N/A", or a brand you do not own. |
| Shipping | Account-level settings or `shipping`; weight if rates depend on it. |

## 2. Identifiers

- `gtin`: required if the product has one assigned by the manufacturer. Only valid GS1 numbers the store has the right to use. Never invent or reuse.
- `mpn`: required if there is no GTIN and the product has a manufacturer part number.
- `identifier_exists` = `no` (Shopify: "custom product" = TRUE) for generic/own-brand items without GTIN and without brand+MPN.

## 3. Country rules that change what is required

| Country / region | Extra |
|---|---|
| BR, FR, DE, JP, UK, US (and free listings everywhere) | Apparel: `color`, `gender`, `age_group` required; `size` for clothing and shoes. `item_group_id` for variants. |
| AU, BR, CZ, FR, DE, IT, JP, NL, ES, CH, UK, US | `multipack` and `is_bundle` when they apply. |
| EU, EFTA, UK | `certification` (e.g. EU energy label) where required; `energy_efficiency_class` where law requires (UK, CH, NO). |
| EU, CH | `unit_pricing_measure` and `unit_pricing_base_measure` for goods sold by weight, volume, length or area (flooring per m², paint per l). |
| US, CA | Price without tax. |
| Language | Title and description in the language of the target country. |

## 4. Variants

- One `item_group_id` (parent SKU) shared by all variants; same base title.
- Each variant: own `id`, `price`, `image_link`, and the variant attributes that differ (`color`, `size`, `material`, `pattern`, `age_group`, `gender`).
- Shopify option names must be consistent: `Color`, `Size`, `Material`, `Pattern` (or the store language's words, the same every time).

## 5. Strongly recommended for every product

`google_product_category` (numeric ID or full path) · `product_type` (your own breadcrumb) · `product_highlight` (2–100 items, ≤150 chars each → the bullets) · `product_detail` (section / attribute / value → the specs table) · `product_length/width/height/weight` · `material` · `color` · `pattern` · `sale_price` + `sale_price_effective_date` when on sale · `custom_label_0–4` for campaigns.

## 6. Category matrix — collect these on top of §1–§5

| Category | Fields to fill (and put in specs) |
|---|---|
| Clothing | color, size, size_system, size_type, gender, age_group, material with fibre %, pattern, fit, care |
| Shoes | color, size (with size system), gender, age_group, material (upper/sole), width |
| Jewellery / watches | color, material (metal, purity), dimensions, gender, age_group, stone |
| Bags / accessories | color, material, dimensions, capacity, gender, age_group |
| Furniture | dimensions (L×W×H), material, color, weight, max load, assembly required, finish |
| Flooring | product type (laminate, vinyl, engineered wood…), plank dimensions, thickness, wear layer / AC rating, coverage per box (m²/sq ft), pieces per box, finish, colour, installation (click/glue), suitable rooms, underlay included, waterproof rating — and unit price per m² in EU/CH |
| Rugs / textiles | dimensions, material, pile height, pattern, colour, care |
| Lighting | dimensions, colour, wattage, bulb type and socket, bulb included, colour temperature (K), lumens, voltage/plug, IP rating, cable length, dimmable, energy class (EU/UK) |
| Kitchen / home | material, capacity, dimensions, set size, dishwasher/oven/microwave safe |
| Electronics | GTIN if any, compatibility, battery, power, plug/voltage, dimensions, CE/UKCA/FCC |
| Toys / baby | age_group, age range, material, pieces, dimensions, safety marking (EN 71, CE, UKCA, CPC) |
| Beauty | volume/weight, skin type, ingredients (no medical claims) — check restricted-content rules |
| Sports / pets | size range, colour, material, dimensions, weight capacity |
| Anything else | §1–§5 + colour, material, dimensions/weight, 5–10 specs |

## 7. Content Google disapproves (keep it out of title, description, images)

Promotional text and calls to action in titles · prices or shipping in the description · watermarks/text on images · misleading or unverifiable claims (medical, "eco", "#1") · capitalisation for emphasis · links to other sites · restricted categories without the right setup (alcohol, health, adult, weapons).

## 8. Store-level checks to report (not fixed by this skill)

Contact details visible · refund/returns policy · shipping policy · secure checkout · prices and availability identical on page and feed · no "coming soon" pages in the feed. Report missing store policies found in Step 1.
