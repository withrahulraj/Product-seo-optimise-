# Image file names and alt text

Search engines read the file name and the alt text to understand an image; screen-reader users hear the alt text instead of seeing the picture. Both must describe the actual image.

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
- Keep the real extension (`.jpg`, `.png`, `.webp`). Shopify's `fileUpdate` only allows the same extension as the original.
- No supplier codes, random strings, `IMG_1234`, dates or brand names you do not own.

Examples:
- `12mm-oak-laminate-flooring-natural-room-view-01.jpg`
- `oak-laminate-flooring-natural-close-up-02.jpg`
- `womens-linen-shirt-white-front-01.webp`
- `rattan-pendant-light-40cm-in-use-03.jpg`
- `laminate-flooring-coverage-size-chart-06.png`

## 2. Alt-text convention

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

## 3. Record every image

Fill `templates/image-rename-map.csv` — one row per image:

`handle, position, variant, view, old_filename, new_filename, alt_text, media_id`

This is the audit trail: the owner can see every change, and an update can be undone.
