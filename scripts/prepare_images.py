#!/usr/bin/env python3
"""Square, resize and convert cleaned product images to WebP with their SEO file names.

Run this AFTER each image has been checked (right product / variant) and cleaned of
source marks (see references/image-standard.md). It does not edit the product:
it only pads to a square canvas, scales down (never up), converts to WebP and
renames. Needs Python 3.8+ and Pillow with WebP support (pip install Pillow).

Usage:
    python3 scripts/prepare_images.py --map image-rename-map.csv --src ./cleaned --out ./webp

The map is templates/image-rename-map.csv: each row's old_filename is read from
--src and written to --out as new_filename (must end in .webp). The width,
height and kb columns are filled in and the map is written to --out.

Options:
    --quality 82        WebP quality for photos (80-85 recommended)
    --max 2048          longest side in px after resizing (never upscales)
    --no-square         keep the original aspect ratio instead of padding to 1:1
    --background white  padding colour (white, or a hex like #f5f5f5)
Rows whose view is size-chart, dimensions or diagram are saved lossless.
Colour profile, EXIF (minus GPS) and XMP (incl. AI-generation tags) are kept.
"""
import argparse
import csv
import os
import sys

try:
    from PIL import Image, ImageOps, features
except ImportError:
    sys.exit("Pillow is required: python3 -m pip install Pillow")

LOSSLESS_VIEWS = {"size-chart", "dimensions", "diagram", "chart"}


def prepare(src_path, out_path, quality, max_side, square, background, lossless):
    im = Image.open(src_path)
    icc = im.info.get("icc_profile")
    xmp = im.info.get("xmp") or im.info.get("XML:com.adobe.xmp")
    exif = im.getexif()
    if 0x8825 in exif:            # GPS IFD
        del exif[0x8825]
    im = ImageOps.exif_transpose(im)  # apply camera rotation, pixels otherwise unchanged
    if "Orientation" in exif or 0x0112 in exif:
        exif[0x0112] = 1
    has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
    im = im.convert("RGBA" if has_alpha else "RGB")

    w, h = im.size
    scale = min(1.0, max_side / max(w, h))
    if scale < 1.0:
        im = im.resize((round(w * scale), round(h * scale)), Image.LANCZOS)
        w, h = im.size
    if square and w != h:
        side = max(w, h)
        canvas = Image.new("RGBA" if has_alpha else "RGB", (side, side),
                           (0, 0, 0, 0) if has_alpha else background)
        canvas.paste(im, ((side - w) // 2, (side - h) // 2))
        im = canvas

    kwargs = {"method": 6}
    if lossless:
        kwargs["lossless"] = True
        kwargs["quality"] = 100
    else:
        kwargs["quality"] = quality
    if icc:
        kwargs["icc_profile"] = icc
    if len(exif):
        kwargs["exif"] = exif.tobytes()
    if xmp:
        kwargs["xmp"] = xmp if isinstance(xmp, bytes) else str(xmp).encode()
    im.save(out_path, "WEBP", **kwargs)
    return im.size, os.path.getsize(out_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--map", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--max", type=int, default=2048)
    ap.add_argument("--no-square", action="store_true")
    ap.add_argument("--background", default="white")
    a = ap.parse_args()
    if not features.check("webp"):
        sys.exit("This Pillow build has no WebP support.")
    os.makedirs(a.out, exist_ok=True)

    with open(a.map, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows, fields = list(reader), reader.fieldnames
    for col in ("width", "height", "kb"):
        if col not in fields:
            fields.append(col)

    names, problems, done = set(), 0, 0
    for r in rows:
        old, new = (r.get("old_filename") or "").strip(), (r.get("new_filename") or "").strip()
        tag = f"{r.get('handle', '?')} #{r.get('position', '?')}"
        if not new.lower().endswith(".webp"):
            print(f"SKIP  {tag}: new_filename '{new}' must end in .webp"); problems += 1; continue
        if new.lower() in names:
            print(f"SKIP  {tag}: duplicate new_filename '{new}'"); problems += 1; continue
        names.add(new.lower())
        src = os.path.join(a.src, old)
        if not os.path.isfile(src):
            print(f"SKIP  {tag}: source file not found: {src}"); problems += 1; continue
        lossless = (r.get("view") or "").strip().lower() in LOSSLESS_VIEWS
        (w, h), size = prepare(src, os.path.join(a.out, new), a.quality, a.max,
                               not a.no_square, a.background, lossless)
        done += 1
        r["width"], r["height"], r["kb"] = w, h, round(size / 1024, 1)
        note = ""
        if min(w, h) < 500:
            note = "  << below Google's 500 px minimum — find a larger source"; problems += 1
        elif min(w, h) < 1500:
            note = "  (under 1500 px — fine, but a larger source is better)"
        print(f"OK    {tag}: {old} -> {new}  {w}x{h}  {size / 1024:.1f} KB{' lossless' if lossless else ''}{note}")

    out_map = os.path.join(a.out, os.path.basename(a.map))
    with open(out_map, "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, fieldnames=fields)
        wr.writeheader()
        wr.writerows(rows)
    print(f"\nWrote {done} WebP file(s) and {out_map}. Problems: {problems}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
