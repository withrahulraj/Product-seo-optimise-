# Image standard — accurate, clean, WebP, well named

Every product image goes through the same six steps, in this order:

```
1 correct image  →  2 clean source marks  →  3 frame and size  →  4 WebP  →  5 SEO file name + image title  →  6 alt text
```

The rule over all of them: **the product in the picture must stay exactly as it is.** You may take away things that were added on top of the photo; you never change the product itself.

Google's image rules quoted here come from Merchant Center's `image_link` help page (support.google.com/merchants/answer/6324350, checked 2026-12-29). Re-check it when a rule decides something.

---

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
1. **Clean originals from the supplier.** Most dropshipping suppliers (CJdropshipping, Zendrop, Spocket, BigBuy, 1688/Alibaba factories) offer unwatermarked image packs for resellers or send them on request. Use these whenever they exist.
2. **Another clean image of the same product from the same supplier listing** (many listings have clean shots next to badged ones).
3. **Remove the mark** — only when the store has the right to use the image (it came from the supplier the store buys from, for reselling that product). Use an editing tool that changes **only the marked area** (crop it out, or fill just the mark region), then compare before/after: everything outside the mark must be pixel-for-pixel the same in look, and the product must look identical.
4. **Own photos** — if none of the above works, flag the image: "owner to replace with own photo".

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

`source_type`: `supplier_clean_pack` · `supplier_listing` · `supplier_listing_cleaned` · `own_photo` · `flagged_replace`.
`cleaning`: what was removed and how (e.g. "seller logo bottom-right cropped out"), or "none needed".

## Final image check (per product)
- [ ] Every image shows this product; variant images match their variant
- [ ] No watermarks, seller logos, badges, promo text, borders or collages left
- [ ] Product unchanged: colour, shape, details identical to the source
- [ ] Main image: product alone, plain background, 75–90% fill, ≥1500 px (or flagged)
- [ ] All images WebP, extension `.webp`, no visible quality loss
- [ ] SEO file names unique, title set, alt text written
- [ ] Images from sources the store may not use were left out and reported
