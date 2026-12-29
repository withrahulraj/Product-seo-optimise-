# Image file names, titles and alt text

Search engines read the file name and the alt text to understand an image; screen-reader users hear the alt text instead of seeing the picture. All three must describe the actual image. This is step 5–6 of the image pipeline in `image-standard.md` (after the image has been checked, cleaned and converted to WebP).

---

## 1. File-name convention

```
[focus-keyword-or-product-type]-[key-attribute]-[variant]-[view]-[nn].[ext]
```

| Part | Example | Rule |
|---|---|---|
| keyword / product type | `oak-laminate-flooring` | the product's focus keyword or its product type |
| key attribute | `12mm` | the spec buyers search with (size, material, capacity) — optional |
| variant | `natural` | the colour/size shown; omit if the image shows no specific variant |
| view | `room-view`, `close-up`, `front`, `side`, `back`, `detail`, `in-use`, `packaging`, `size-chart`, `dimensions` | what the shot is |
| nn | `01` | position, two digits |

Rules:
- Lower case, words joined by hyphens, ASCII letters and digits only (transliterate accents: `é` → `e`).
- ≤60 characters before the extension. Cut the key attribute first if too long.
- Unique across the whole store (check Step 1's list; add the variant or number if it clashes).
- Extension `.webp` after conversion (`image-standard.md` §4). The extension must match the real format. Shopify's `fileUpdate` only renames within the same extension, so a converted image is uploaded as a new file with its new name.
- No supplier codes, random strings, `IMG_1234`, dates or brand names you do not own.

Examples:
- `12mm-oak-laminate-flooring-natural-room-view-01.webp`
- `oak-laminate-flooring-natural-close-up-02.webp`
- `womens-linen-shirt-white-front-01.webp`
- `rattan-pendant-light-40cm-in-use-03.webp`
- `laminate-flooring-coverage-size-chart-06.webp`

## 2. Image title

A short, readable name for the image: Title Case, spaces not hyphens, ≤70 characters.

Formula: `[Product name] – [Variant], [View]`

Examples:
- `12mm Oak Laminate Flooring – Natural Oak, Room View`
- `Women's Linen Shirt – White, Front`
- `Laminate Flooring Coverage Chart`

Where it goes:
- **WordPress/WooCommerce:** the attachment **Title** (WordPress otherwise copies the raw file name). Optional **Caption**: a short line only if the theme shows captions.
- **Shopify:** no separate image-title field — record it in `optimized.json` and the rename map; the file name and alt text do the SEO work.

## 3. Alt-text convention

One plain sentence (or phrase) describing what the image shows, ≤125 characters.

Formula: `[Product] in [variant] [view/setting], [one useful detail]`

| Image | Good alt | Bad alt |
|---|---|---|
| Main | `12mm natural oak laminate flooring in a bright living room with white walls` | `laminate flooring oak flooring cheap flooring best laminate` |
| Close-up | `Close-up of the embossed wood grain on a natural oak laminate plank` | `image of floor` |
| Variant | `Women's linen shirt in sage green, worn open over a white vest` | `shirt` |
| Size chart | `Size chart for the women's linen shirt with chest and length in cm` | `size chart` |
| Packaging | `Pack of 8 laminate planks covering 1.48 m², shown with the box` | `` |

Rules:
- The **main image** alt contains the focus keyword naturally (Rank Math test).
- Other images: describe them; use a secondary keyword only if it is the honest description.
- No "image of", "picture of", no keyword lists, no promo text ("sale", "free shipping"), no emojis.
- Variant images name the variant and are attached to that variant.
- Decorative images with no information (rare on product pages): empty alt.
- Write in the store's language.

## 4. Record every image

Fill `templates/image-rename-map.csv` — one row per image:

`handle, position, variant, view, source_type, cleaning, old_filename, new_filename, title, alt_text, width, height, kb, media_id`

This is the audit trail: the owner can see every change, and an update can be undone.
