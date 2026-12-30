# Image standard — accurate, clean, WebP, well named

Every product image goes through the same six steps, in this order:

```
0 find usable images  →  1 correct image  →  2 clean source marks  →  3 frame and size  →  4 WebP  →  5 SEO file name + image title  →  6 alt text
```

The rule over all of them: **the product in the picture must stay exactly as it is.** You may take away things that were added on top of the photo; you never change the product itself.

Google's image rules quoted here come from Merchant Center's `image_link` help page (support.google.com/merchants/answer/6324350, checked 2026-12-29). Re-check it when a rule decides something.

---

## 0. Find usable images for every product — try hard before flagging

Goal: every product leaves the run with a clean main image and ideally 4+ gallery images, found by you. A product is handed back for the owner's own photo **only** after the full search below finds nothing the store may legally use.

### 0.1 Where to look, in order
| # | Source | Usable for | Notes |
|---|---|---|---|
| 1 | **The supplier's clean image pack** (download link, "images" tab, product media folder) | main + gallery | CJdropshipping, Zendrop, Spocket, BigBuy, Syncee, AutoDS and most 1688/Alibaba factories provide them for resellers. |
| 2 | **All images on the supplier listing** — every gallery slot, every variant swatch, the description images, the video frames | main + gallery | Badged listings usually also carry clean shots; variant swatch images are often clean. |
| 3 | **The factory / original listing** of the identical product (1688, Alibaba, Made-in-China, Global Sources) — find it with a **reverse image search** of the supplier's main photo | main + gallery | The factory's photo is usually the clean original that resellers added logos to. Same factory images = images the supply chain shares for reselling. |
| 4 | **Other wholesale/dropship suppliers of the identical product** that publish images for their resellers (CJ, Zendrop, Spocket, BigBuy, DHgate, AliExpress sellers in the same supply chain) | main + gallery | Only where the listing is a supplier offering the product to resellers. Check it is the identical item (same mould, pattern, parts, dimensions). |
| 5 | **The manufacturer's media/press kit** for products with a real model number | main + gallery | Only if the kit allows retailers to use it. |
| 6 | **Truly license-free sources** — CC0/public-domain or royalty-free with commercial use allowed (Unsplash, Pexels, Pixabay, Wikimedia Commons CC0) | **gallery only**: lifestyle, room or context shots | They almost never show the exact item, and Google requires the main image to show the exact product. Never use them as the main image unless they really show this exact product. Record the licence and the page URL. |
| 7 | **Owner's own photos** | everything | The fallback — flag the product. |

### 0.2 Never use
- Images from **competitor or brand retail stores** (Shopify stores, brand sites, Amazon/eBay listings by other sellers) — even if the product is identical.
- **Stock-photo sites** with watermarks or paid licences (Shutterstock, Getty, Adobe Stock, iStock, Alamy…), and any image whose licence you cannot see.
- Images of a **different or similar** product.
- Never remove a watermark from any of these to make it usable. If the only images left for a product are like this, the product is flagged.

### 0.3 Search well
- Reverse image search (Google Lens, Bing Visual Search, Yandex, AliExpress/1688 image search) on the supplier's main photo *and* on one detail photo.
- Text search with the model number, the factory's product title, and the product type + key spec.
- Check every result is the **identical** product before using it (shape, parts, pattern, logo-free surfaces, dimensions in the spec).
- Log what you searched in `images_search` for every product that still ends up short of images, so the owner sees the effort and the reason.

### 0.4 When a product is short of images
- **No legally usable main image at all** → the product is **held** (`listing_status: held`, a `type: image` pending entry with reason and what was searched; SKILL.md §5). Finish everything else for it (copy, SEO, variants, GMC fields) and upload it as a draft with any legitimate gallery images, so it can go live the moment the owner adds a photo. Every other product still publishes.
- **A usable main image but fewer than 4 total** → not a blocker; add what you found, note the count.
- **A variant without its own image** → find one from steps 1–4 (variant swatches and the factory listing usually have it); if none exists, the variant uses the main image, the product still publishes, and the report notes it.

## 1. Correct image — the right product, the right variant

For every image, before any editing:
- It shows **this exact product** (same model, shape, material, pattern, parts) — not a similar item, a different size, or a mock-up. Compare it with the supplier's spec and the other images.
- Variant images show **the right variant**: a "Grey Oak" image is attached to the Grey Oak variant and actually shows grey oak. Colour in the photo must match the colour name.
- The main image shows **only what is sold**. Props are fine in lifestyle shots, but things that are not included must not appear in the main image (Google).
- No duplicates: drop exact or near-identical copies.
- If an image fails these checks, leave it out and say so in the report. Never "fix" a wrong image by editing it into the right product.

## 2. Clean source marks — and only source marks

**What counts as a source mark** (added on top of the photo, not part of the product):
supplier or marketplace watermarks · seller/shop logos and store names · "AliExpress / 1688 / Hot sale / Free shipping / New" stickers and badges · price, discount or promo text · borders and frames · collage grids made of several photos · QR codes and barcodes added in editing.

**What is part of the product and must stay:** a logo or text printed on the product itself, the packaging if it is sold with it, real textures, real colours, real shadows on the product.

**Order of preference — the cleanest legal source first:**
1. **A clean version of the same photo** from §0 (supplier pack, clean gallery slot, factory original found by reverse image search). This solves most badged images without editing.
2. **Remove the mark** — only when the store has the right to use the image (it came from the supplier the store buys from, or another supplier in §0.1 rows 1–4, for reselling that product). Use an editing tool that changes **only the marked area** (crop it out, or fill just the mark region), then compare before/after: everything outside the mark must be pixel-for-pixel the same in look, and the product must look identical.
3. **Own photos** — if none of the above works, flag the image: "owner to replace with own photo".

Never remove watermarks from images that belong to someone else: stock photo sites, other brands, competitor stores, photographers, or images found by image search. Removing their watermark or copyright notice can break copyright law, and Google rejects stock watermarks anyway. Leave those images out and report them.

**Allowed edits:** remove source marks (above) · crop out borders or collage edges · pad to a square canvas with a plain white or neutral background · resize · convert format · straighten a crooked crop.

**Not allowed:** changing the product's colour, shape, size, texture or details · beautifying or retouching the product · adding or removing product parts · AI "regeneration" or upscaling that redraws the product · swapping backgrounds on the main image in a way that changes the product's look · adding text, logos, badges, frames or stickers of your own. If an AI tool was used for any edit, keep its AI-generation metadata (Google requires the IPTC DigitalSourceType tag to stay).

## 3. Frame and size

| Rule | Value |
|---|---|
| Shape | Square (1:1) for the main image and most gallery images; pad, don't stretch |
| Product fill | 75–90% of the frame on the main image (Google) |
| Size | ≥1500×1500 px where the source allows (Google recommends ~1500); never below 800×800; Google's hard minimum is 500×500 and it rises from 31 Jan 2027 |
| Never upscale | If the source is small, keep its size and flag it ("owner to supply larger image") rather than invent detail |
| Max | Longest side 2048 px for the store is plenty; Google's ceiling is 64 MP / 16 MB |
| Background (main) | Plain white or light neutral preferred; real-scene shots go in the gallery |
| Order | 1 main (product alone) → 2 lifestyle/in-use → 3 details/close-ups → 4 scale/dimensions → 5 packaging/what's included → size chart last |

## 4. Convert to WebP

WebP files are usually 25–35% smaller than JPEG/PNG at the same visual quality, so pages load faster (Core Web Vitals, SEO).

- Format: **WebP**, quality **80–85** for photos (lossy), **lossless** for images with text or flat graphics (size charts, diagrams).
- Keep the colour profile (sRGB). Keep metadata that must stay (AI-generation tags); drop camera GPS data.
- Check the result at 100%: no visible blockiness, banding or colour shift on the product. If the product looks different, raise the quality.
- Target file size: main images ideally under ~200 KB, gallery under ~150 KB, never at the cost of visible quality.
- Tool: `scripts/prepare_images.py` (Pillow), or `cwebp -q 82 in.jpg -o out.webp`, or ImageMagick `convert in.jpg -quality 82 out.webp`.

Where the store serves the images:
- **Shopify** accepts WebP uploads, and Google Merchant Center accepts WebP (`.webp`) in `image_link`. (Shopify's CDN also serves modern formats to browsers on its own, but uploading WebP keeps the original light and the file name honest.)
- **WordPress/WooCommerce** supports WebP uploads natively (WordPress 5.8+). If the host's image library lacks WebP support, thumbnails won't generate — check one upload first.
- The file extension must match the real format (`.webp` for WebP), or Google reports "Unsupported image type".

In **update mode** a format change means uploading a new file and detaching the old one from the product. That replaces live images, so list the products and images first and get the owner's yes (see `shopify-upload.md` §5).

## 5. SEO file name and image title

**File name** — convention in `image-naming-alt.md` §1, ending in `.webp`:
`12mm-oak-laminate-flooring-natural-room-view-01.webp`

**Image title** — a short, readable name for the image (Title Case, no hyphens), for example `12mm Oak Laminate Flooring – Natural Oak, Room View`.
- **WordPress/WooCommerce:** set the attachment **Title** (and optionally **Caption** with the same or a short descriptive line). WordPress otherwise copies the raw file name into the title.
- **Shopify:** Shopify has no separate image-title field; the file name and alt text carry this. Record the title in `optimized.json` and the rename map anyway (it is reused for WooCommerce and for themes/apps that show a caption).

## 6. Alt text

Convention in `image-naming-alt.md` §2: one plain sentence describing what the image shows, ≤125 characters, focus keyword naturally in the main image's alt.

---

## Per-image record

Each image in `optimized.json` carries:

```json
{
  "position": 1,
  "variant": "Natural Oak",
  "view": "room-view",
  "source_url": "https://supplier.example/img/123.jpg",
  "source_page": "https://supplier.example/item/123",
  "source_type": "supplier_clean_pack",
  "accuracy_check": "matches product and variant",
  "cleaning": "none needed",
  "old_filename": "HTB1x9kLa8r0gK0jSZFnq6zRRXXaU.jpg",
  "filename": "12mm-oak-laminate-flooring-natural-room-view-01.webp",
  "format": "webp",
  "width": 1600, "height": 1600, "bytes": 182000,
  "title": "12mm Oak Laminate Flooring – Natural Oak, Room View",
  "alt": "12mm natural oak laminate flooring in a bright living room with white walls"
}
```

`source_page` is the listing or catalogue page where you found the image (logged in the journal for this product); `check_listing.py` fails an image without it. `source_type`: `supplier_clean_pack` · `supplier_listing` · `supplier_listing_cleaned` · `factory_original` · `other_supplier` · `manufacturer_kit` · `license_free` (gallery only; add `licence` and `licence_url`) · `own_photo` · `flagged_replace`.

Per product, when images are short: `"images_search": {"searched": ["reverse image search on main photo", "1688 image search", "CJ catalogue", "model number on Google"], "result": "no clean main image; 2 gallery images from factory listing"}`.
`cleaning`: what was removed and how (e.g. "seller logo bottom-right cropped out"), or "none needed".

## Final image check (per product)
- [ ] Every image shows this product; variant images match their variant
- [ ] No watermarks, seller logos, badges, promo text, borders or collages left
- [ ] Product unchanged: colour, shape, details identical to the source
- [ ] Main image: product alone, plain background, 75–90% fill, ≥1500 px (or flagged)
- [ ] All images WebP, extension `.webp`, no visible quality loss
- [ ] SEO file names unique, title set, alt text written
- [ ] Full search (§0) done before any image was flagged; search logged for short products
- [ ] No images from competitor stores, brand sites or paid stock; license-free images only in the gallery, licence recorded
