#!/usr/bin/env python3
"""Validate optimized.json against the product-seo-optimizer rules.

Usage:
    python3 scripts/check_listing.py run/optimized.json                  # journal + selection next to it
    python3 scripts/check_listing.py run/optimized.json --journal run/worklog.jsonl --selection run/selection.csv
    python3 scripts/check_listing.py examples/optimized-product.example.json --example
    python3 scripts/check_listing.py run/optimized.json --json report.json

Besides the listing rules it enforces the research and time gates (SKILL.md
section 0): the run's work journal (scripts/worklog.py) must be sound and
finished with every phase and product floor met; every keyword source, SERP
competitor, looked-up source, image source page and live read-back must be a
page the journal recorded for that product; quotes for looked-up values must be
found on the saved page snapshots; every candidate must appear in selection.csv.

Checks each product for Rank Math-style on-page SEO, Google Merchant Center
basics, variants (unique SKUs, complete options), extra sections and images
(WebP, size, SEO file name, title, alt text), then compares products with each
other (duplicate focus keywords, handles, SKUs, image names and look-alike
descriptions). Prints FAIL / WARN lines and exits 1 if anything FAILs.
Python 3.8+, no dependencies.
"""
import argparse
import csv
import html
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import worklog as wl  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMPLES_DIR = os.path.realpath(os.path.join(HERE, "..", "examples"))
GOOGLE_HOSTS = ("google.", "trends.google")
PLACEHOLDER_HOSTS = ("example.com", "example.org", "example.net", "supplier.example", "yourstore.example", "localhost")
JOURNAL_TOLERANCE_MIN = 3.0

PROMO_WORDS = ["free shipping", "free delivery", "sale", "best price", "cheapest",
               "buy now", "limited time", "discount", "% off", "best seller", "#1"]
GENERIC_BRANDS = {"generic", "n/a", "na", "none", "unbranded", "no brand", "oem"}
FILLER = ["high-quality", "high quality", "premium quality", "must-have", "elevate",
          "game-changer", "perfect for everyone", "look no further"]
HANDLE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FILE_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*\.(jpe?g|png|webp|gif|avif)$")
SKU_RE = re.compile(r"^[A-Z0-9]+(?:-[A-Z0-9]+)*$")
VAGUE_VALUES = {"as picture", "as shown", "as the picture", "default", "other", "random",
                "mixed", "photo color", "picture color", "n/a", ""}


class _Text(HTMLParser):
    """Collects plain text, headings, paragraphs and links from description HTML."""

    def __init__(self):
        super().__init__()
        self.parts, self.headings, self.paragraphs, self.links = [], [], [], []
        self._tag_stack, self._buf = [], []

    def handle_starttag(self, tag, attrs):
        self._tag_stack.append(tag)
        if tag in ("h1", "h2", "h3", "h4", "p", "li", "td", "th"):
            self._buf = []
        if tag == "a":
            self.links.append(dict(attrs).get("href", ""))
        if tag in ("br",):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        text = " ".join("".join(self._buf).split())
        if tag in ("h1", "h2", "h3", "h4"):
            self.headings.append(text)
        elif tag == "p":
            self.paragraphs.append(text)
        if tag in ("h1", "h2", "h3", "h4", "p", "li", "td", "th"):
            self.parts.append(" ")
        if self._tag_stack and self._tag_stack[-1] == tag:
            self._tag_stack.pop()

    def handle_data(self, data):
        self.parts.append(data)
        self._buf.append(data)

    def text(self):
        return " ".join(html.unescape("".join(self.parts)).split())


def words(text):
    return re.findall(r"[\w'’²°%-]+", text.lower())


def kw_pattern(kw):
    tokens = [re.escape(t) for t in kw.lower().split()]
    return re.compile(r"(?<![\w-])" + r"\s+".join(tokens) + r"s?(?![\w-])", re.I)


def contains(text, kw):
    return bool(kw) and bool(kw_pattern(kw).search(text or ""))


def shingles(text, n=5):
    w = words(text)
    return {" ".join(w[i:i + n]) for i in range(max(0, len(w) - n + 1))}


def check_product(p, out):
    seo = p.get("seo", {}) or {}
    kw = (seo.get("focus_keyword") or "").strip()
    name = p.get("handle") or p.get("title") or "?"

    def fail(msg):
        out.append(("FAIL", name, msg))

    def warn(msg):
        out.append(("WARN", name, msg))

    # ---- Title (= GMC title)
    title = p.get("title", "") or ""
    if not title:
        fail("title is empty")
    if len(title) > 150:
        fail(f"title is {len(title)} chars (GMC max 150)")
    low = title.lower()
    for w in PROMO_WORDS:
        if w in low:
            fail(f"title contains promo text '{w}'")
    if re.search(r"\b[A-Z]{4,}\b", title) and not re.search(r"\b(AC\d|LED|USB|UKCA|IP\d\d)\b", title):
        warn("title has a word in ALL CAPS")
    if kw and not contains(title, kw) and not all(t in low for t in kw.lower().split()):
        warn("focus keyword words not all present in product title")

    # ---- Focus keyword
    if not kw:
        fail("no focus keyword")
    elif not 2 <= len(kw.split()) <= 6:
        warn(f"focus keyword '{kw}' has {len(kw.split())} words (aim 2-5)")

    # ---- SEO title
    st = seo.get("seo_title", "") or ""
    if not st:
        fail("SEO title is empty")
    else:
        if len(st) > 60:
            fail(f"SEO title is {len(st)} chars (max 60, or Google cuts it)")
        m = kw_pattern(kw).search(st) if kw else None
        if kw and not m:
            fail("focus keyword missing from SEO title")
        elif m and m.start() > len(st) / 2:
            fail("focus keyword is not in the first half of the SEO title")

    # ---- Meta description
    md = seo.get("meta_description", "") or ""
    if not md:
        fail("meta description is empty")
    else:
        if not 120 <= len(md) <= 160:
            fail(f"meta description is {len(md)} chars (must be 120-160)")
        if kw and not contains(md, kw):
            fail("focus keyword missing from meta description")
        elif kw and len(kw_pattern(kw).findall(md)) > 1:
            warn("focus keyword repeated in meta description")

    # ---- Handle
    h = p.get("handle", "") or ""
    if not HANDLE_RE.match(h):
        fail(f"handle '{h}' must be lower case letters/digits joined by hyphens")
    if len(h) > 60:
        warn(f"handle is {len(h)} chars (keep <=60 so the URL stays <=75)")
    if kw and not all(t in h.split("-") or t.rstrip("s") in h.split("-") for t in words(kw)):
        fail("focus keyword missing from handle")

    # ---- Description
    parser = _Text()
    parser.feed(p.get("description_html", "") or "")
    text = parser.text()
    wl = words(text)
    n = len(wl)
    if n < 200:
        fail(f"description has {n} words (min 200)")
    if len(text) > 5000:
        fail(f"description plain text is {len(text)} chars (GMC max 5,000)")
    if kw and n:
        m = kw_pattern(kw).search(text)
        if not m:
            fail("focus keyword missing from description")
        else:
            pos_words = len(words(text[:m.start()]))
            if pos_words > max(1, n * 0.10):
                fail("focus keyword not in the first 10% of the description")
            count = len(kw_pattern(kw).findall(text))
            density = count / n * 100
            if density > 2.5:
                fail(f"keyword density {density:.1f}% (max 2.5%)")
            elif density < 0.5:
                fail(f"keyword density {density:.1f}% ({count}x in {n} words; min 0.5%, aim 1-1.5%)")
            elif not 1.0 <= density <= 1.5:
                warn(f"keyword density {density:.1f}% ({count}x in {n} words; aim 1-1.5%)")
        if not any(contains(hd, kw) for hd in parser.headings):
            fail("focus keyword not in any subheading")
    for sk in seo.get("secondary_keywords", []) or []:
        if not contains(text, sk):
            fail(f"secondary keyword '{sk}' not in description")
    if n > 300 and len(parser.headings) < n // 200:
        warn("few subheadings for the length (aim one every ~150 words)")
    for para in parser.paragraphs:
        pw = len(words(para))
        if pw > 90:
            fail(f"paragraph of {pw} words (max 90, aim <=60): '{para[:50]}...'")
        elif pw > 60:
            warn(f"paragraph of {pw} words (aim <=60): '{para[:50]}...'")
    tl = text.lower()
    for w in FILLER:
        if w in tl:
            fail(f"filler phrase '{w}' — replace with a specific fact")
    if re.search(r"[£$€]\s?\d", text):
        fail("description mentions a price (GMC: keep prices out)")
    for link in parser.links:
        if re.match(r"https?://", link or ""):
            fail(f"external link in description: {link}")
    if not parser.links:
        fail("no internal link to a collection or related product")

    # ---- Bullets / specs
    hl = p.get("product_highlights", []) or []
    if not 4 <= len(hl) <= 6:
        fail(f"{len(hl)} bullets (must be 4-6)")
    for b in hl:
        if len(b) > 150:
            fail(f"bullet over 150 chars: '{b[:40]}...'")
    if not p.get("product_details"):
        fail("no specifications (product_details)")

    # ---- GMC basics
    g = p.get("gmc", {}) or {}
    brand = (g.get("brand") or p.get("vendor") or "").strip()
    if not brand or brand.lower() in GENERIC_BRANDS:
        fail(f"brand '{brand}' is empty or generic")
    if not (g.get("gtin") or g.get("mpn") or str(g.get("identifier_exists", "")).lower() == "no"):
        fail("needs a real GTIN, an MPN, or identifier_exists = no")
    if not (p.get("google_product_category") or {}).get("path") and not (p.get("google_product_category") or {}).get("id"):
        fail("no Google product category")
    missing = (p.get("gmc_audit") or {}).get("missing") or []
    if missing:
        warn("GMC fields still missing: " + ", ".join(missing))
    # ---- Variants
    variants = p.get("variants", []) or []
    if not variants:
        fail("no variants (a simple product still needs one variant with SKU and price)")
    skus, combos, groups = [], [], set()
    img_positions = {im.get("position") for im in (p.get("images") or [])}
    for v in variants:
        sku = (v.get("sku") or "").strip()
        if not sku:
            fail("a variant has no SKU")
        elif not SKU_RE.match(sku):
            warn(f"SKU '{sku}' should be upper case letters/digits joined by hyphens")
        elif len(sku) > 30:
            warn(f"SKU '{sku}' is longer than 30 characters")
        skus.append(sku)
        if not v.get("price"):
            fail(f"variant {sku or '?'} has no price")
        opts = v.get("options") or {}
        if len(variants) > 1 and not opts:
            fail(f"variant {sku or '?'} has no option values")
        for k, val in opts.items():
            if str(val).strip().lower() in VAGUE_VALUES or re.fullmatch(r"[A-Z]?\d{1,3}", str(val).strip()):
                warn(f"variant {sku or '?'}: option {k} = '{val}' is vague or a supplier code — use a customer-facing value")
        combos.append(tuple(sorted((k, str(val).strip().lower()) for k, val in opts.items())))
        if v.get("item_group_id"):
            groups.add(v["item_group_id"])
        ip = v.get("image_position")
        if len(variants) > 1 and ip is None:
            warn(f"variant {sku or '?'} has no image")
        elif ip is not None and img_positions and ip not in img_positions:
            warn(f"variant {sku or '?'} points to image {ip}, which is not in images")
    for sku in {x for x in skus if x and skus.count(x) > 1}:
        fail(f"duplicate SKU '{sku}' inside the product")
    if len(combos) != len(set(combos)):
        fail("two variants have the same option combination")
    if len(groups) > 1:
        warn("variants carry different item_group_id values")
    if len(variants) > 1 and not (p.get("item_group_id") or groups):
        fail("variants need a shared item_group_id")
    vs = p.get("variants_source") or {}
    if vs.get("conflicts"):
        warn("source conflicts recorded for variant data — check before publishing")
    shown = (text + " " + " ".join(str(d.get("value", "")) for d in (p.get("product_details") or []))).lower()
    for lu in vs.get("looked_up") or []:
        fld = lu.get("field", "?")
        conf = str(lu.get("confidence", "")).lower()
        if conf not in ("high", "medium", "low"):
            fail(f"looked-up '{fld}' has no confidence level (high/medium/low)")
        srcs = lu.get("sources") or ([lu["source"]] if lu.get("source") else [])
        if not srcs:
            fail(f"looked-up '{fld}' has no sources")
        val = str(lu.get("value", "")).strip().lower()
        if conf == "low" and val and len(val) > 2 and val in shown:
            fail(f"low-confidence value for '{fld}' ('{lu.get('value')}') appears in the listing — it must not go live; leave it out")
        if conf == "medium":
            warn(f"medium-confidence value for '{fld}' — listed in the report for the owner")

    # ---- GMC risk (selection step)
    risk = p.get("gmc_risk") or {}
    if not risk:
        fail("no gmc_risk record from the selection step")
    else:
        if risk.get("hard_stop"):
            fail(f"selected product has a hard stop ('{risk['hard_stop']}') — it must be set aside")
        if str(risk.get("level", "")).lower() == "high":
            fail("high-risk product selected — set it aside")
        lines = risk.get("lines") or {}
        if str(risk.get("level", "")).lower() == "medium" and any(int(v) >= 3 for v in lines.values() if str(v).isdigit()):
            fail("medium-risk product with a risk line at 3 — set it aside")

    # ---- Listing status: ready (publish live) or held (no legitimate main image)
    status = p.get("listing_status")
    pend = p.get("pending") or []
    if status not in ("ready", "held"):
        fail("listing_status must be 'ready' (publish live) or 'held'")
    for it in pend:
        if it.get("type") not in ("image", "field"):
            fail(f"pending item '{it.get('field', '?')}' needs type 'image' or 'field'")
        if not it.get("reason") or not it.get("searched"):
            fail(f"pending item '{it.get('field', '?')}' needs a reason and what was searched")
    tags = [t.lower() for t in (p.get("tags") or [])]
    has_img_item = any(it.get("type") == "image" for it in pend)
    has_field_item = any(it.get("type") == "field" for it in pend)
    if status == "ready" and has_img_item:
        fail("a product with no legitimate main image cannot be 'ready' — it must be 'held'")
    if status == "held":
        if not pend:
            fail("held product needs a pending entry saying why")
        if "held" not in tags:
            warn("held product should carry the 'held' tag (plus pending-image)")
    if has_field_item and "pending-data" not in tags:
        warn("product with a left-out field should carry the 'pending-data' tag")
    pend_img = has_img_item

    # ---- Images
    imgs = p.get("images", []) or []
    if not imgs:
        if pend_img:
            warn("no legitimate image — held for the owner's own photo")
        else:
            fail("no images and no pending image entry — run the full image search (image-standard.md §0), then hold the product if nothing is legitimate")
    elif len(imgs) < 4:
        if p.get("images_search"):
            warn(f"{len(imgs)} images (Rank Math recommends >=4); search logged in images_search")
        else:
            fail(f"{len(imgs)} images: use 4+ where the sources have them, or log the full search in images_search")
    for i, im in enumerate(sorted(imgs, key=lambda x: x.get("position", 99))):
        fn = im.get("filename", "") or ""
        alt = (im.get("alt") or "").strip()
        title = (im.get("title") or "").strip()
        tag = f"image {im.get('position', i + 1)}"
        if not FILE_RE.match(fn):
            fail(f"{tag}: file name '{fn}' must be lower-case-hyphenated with an image extension")
        stem, ext = (fn.rsplit(".", 1) + [""])[:2]
        ext = ext.lower()
        if len(stem) > 60:
            warn(f"{tag}: file name is {len(stem)} chars before the extension (aim <=60)")
        if ext and ext != "webp":
            warn(f"{tag}: .{ext} — convert to WebP for faster pages")
        fmt = (im.get("format") or "").lower().replace("jpeg", "jpg")
        if fmt and ext and fmt != ext.replace("jpeg", "jpg"):
            fail(f"{tag}: format '{fmt}' does not match the .{ext} extension")
        old = im.get("old_filename") or ""
        if old and "." in old and ext:
            oe = old.rsplit(".", 1)[1].lower().replace("jpeg", "jpg")
            if oe != ext.replace("jpeg", "jpg") and ext != "webp":
                fail(f"{tag}: extension changed from .{oe} to .{ext} without converting to WebP")
        if re.search(r"(img|dsc|image|photo)[_-]?\d{3,}|[a-z0-9]{20,}", stem):
            warn(f"{tag}: file name still looks like a camera/supplier code")
        if not alt:
            fail(f"{tag}: alt text is empty")
        elif len(alt) > 125:
            fail(f"{tag}: alt text is {len(alt)} chars (max 125)")
        if re.match(r"(image|picture|photo) of\b", alt.lower()):
            warn(f"{tag}: alt starts with '{alt.split()[0]} of' — describe the scene instead")
        if any(w in alt.lower() for w in PROMO_WORDS):
            warn(f"{tag}: alt text has promo words")
        if not title:
            fail(f"{tag}: no image title")
        else:
            if len(title) > 70:
                warn(f"{tag}: image title is {len(title)} chars (aim <=70)")
            if "-" in title.replace(" - ", "").replace("–", "") and " " not in title:
                warn(f"{tag}: image title looks like a file name — write it as readable words")
        w_, h_ = im.get("width"), im.get("height")
        if w_ and h_:
            short = min(int(w_), int(h_))
            if short < 500:
                fail(f"{tag}: {w_}x{h_} px is below Google's 500x500 minimum")
            elif short < 800:
                warn(f"{tag}: {w_}x{h_} px is small (aim >=1500; flag for a larger source)")
            if i == 0 and int(w_) != int(h_):
                fail(f"{tag}: main image is not square")
        st_ = (im.get("source_type") or "")
        if st_ == "flagged_replace":
            warn(f"{tag}: flagged for the owner to replace")
            if not (p.get("images_search") or pend_img):
                warn(f"{tag}: flagged without a logged search — search the full source ladder first, then hold the product")
        if st_ == "license_free":
            if i == 0:
                fail(f"{tag}: license-free image used as the main image — it must show the exact product (use it in the gallery)")
            if not (im.get("licence") and im.get("licence_url")):
                warn(f"{tag}: license-free image without licence and licence_url")
        if not str(im.get("cleaning", "")).strip():
            fail(f"{tag}: no note of what was cleaned (write 'none needed' if nothing)")
        if not str(im.get("accuracy_check", "")).strip():
            fail(f"{tag}: no accuracy_check (does it show this exact product and variant?)")
        if i == 0 and kw and not contains(alt, kw) and not all(t in alt.lower() for t in words(kw)):
            fail("main image alt text does not contain the focus keyword")
    return kw, h, text, [im.get("filename", "") for im in imgs], [v.get("sku", "") for v in variants]


def real_url(u):
    pu = urlparse(str(u or "").strip())
    if pu.scheme not in ("http", "https") or not pu.netloc or "<" in str(u) or "..." in str(u):
        return False
    host = pu.netloc.lower().split(":")[0]
    return not any(host == h or host.endswith("." + h) or host.endswith(h) for h in PLACEHOLDER_HOSTS)


def src_urls(lu):
    out = []
    for s in lu.get("sources") or ([lu["source"]] if lu.get("source") else []):
        out.append(s.get("url") if isinstance(s, dict) else s)
    return out


def gate_product(p, out, js, snaps):
    """Research gates that need the run journal (not checked for the shipped example)."""
    name = p.get("handle") or p.get("title") or "?"
    item = p.get("source_sku") or p.get("handle")

    def fail(msg):
        out.append(("FAIL", name, msg))

    own = [x for x in js["pages"] if x.get("item") == item]
    own_urls = {wl.norm_url(x.get("url")) for x in own}
    if item not in js["items"]:
        fail(f"G1 journal: no work window (worklog.py item-start/item-end {item}) for this product")

    seo = p.get("seo") or {}
    ks = [k for k in seo.get("keyword_sources") or [] if isinstance(k, dict) and real_url(k.get("url"))]
    if len(ks) < 3:
        fail(f"G2 keyword research: {len(ks)} keyword_sources with a real URL (need 3: autocomplete, Shopping, marketplace...)")
    elif not any(any(h in urlparse(k["url"]).netloc.lower() for h in GOOGLE_HOSTS) for k in ks):
        fail("G2 keyword research: no Google source (autocomplete, Trends or Shopping results in the target country)")
    sc = [c for c in seo.get("serp_competitors") or [] if isinstance(c, dict) and real_url(c.get("url"))]
    if len(sc) < 3 or len({wl.domain_of(c["url"]) for c in sc}) < 2:
        fail("G2 keyword research: need 3+ serp_competitors (product pages ranking for the focus keyword, 2+ websites) "
             "with what they do well and badly")
    for c in sc:
        if len(str(c.get("note", "")).strip()) < 20:
            fail(f"G2 keyword research: serp competitor {c.get('url')} has no note on what it does well/badly")
            break
    for label, lst in (("keyword source", ks), ("serp competitor", sc)):
        for k in lst:
            if wl.norm_url(k["url"]) not in own_urls:
                fail(f"G3 journal: {label} {k['url']} was never opened for {item} in the journal")
                break
            if k.get("checked_at") and not wl.match_page(js, k["url"], k["checked_at"], item=item,
                                                          tolerance_min=JOURNAL_TOLERANCE_MIN):
                fail(f"G3 journal: {label} {k['url']} checked_at {k['checked_at']} doesn't match the journal")
                break

    vs = p.get("variants_source") or {}
    for lu in vs.get("looked_up") or []:
        fld = lu.get("field", "?")
        conf = str(lu.get("confidence", "")).lower()
        urls = [u for u in src_urls(lu) if real_url(u)]
        if conf == "high" and (len(urls) < 2 or len({wl.domain_of(u) for u in urls}) < 2):
            fail(f"G4 looked-up '{fld}': high confidence needs 2+ source URLs on 2+ different websites")
        elif conf == "medium" and not urls:
            fail(f"G4 looked-up '{fld}': medium confidence needs at least one source URL")
        if conf in ("high", "medium"):
            if len(str(lu.get("quote", "")).strip()) < 2:
                fail(f"G4 looked-up '{fld}': no quote (the exact words or number from the source page)")
            for u in urls:
                if wl.norm_url(u) not in own_urls:
                    fail(f"G3 journal: source {u} for '{fld}' was never opened for {item} in the journal")
                    break
            saved = [t for u in urls for t in snaps.get(wl.norm_url(u), [])]
            if not saved:
                fail(f"G5 snapshots: no source page for '{fld}' was saved (worklog.py page --snapshot)")
            elif not lu.get("quote_from_image") and not wl.quote_found(lu.get("quote"), saved):
                fail(f"G5 snapshots: quote for '{fld}' ('{str(lu.get('quote'))[:50]}') is not on the saved source page")

    for im in p.get("images") or []:
        sp = im.get("source_page")
        if not real_url(sp):
            fail(f"G6 images: image {im.get('position')} has no source_page (the listing page the image came from)")
        elif wl.norm_url(sp) not in own_urls:
            fail(f"G6 images: source page {sp} for image {im.get('position')} was never opened for {item}")

    up = p.get("upload") or {}
    if p.get("listing_status") == "ready" and up.get("status") == "published":
        live = up.get("online_store_url")
        if not real_url(live) or up.get("read_back_ok") is not True:
            fail("G7 read-back: published product needs online_store_url and read_back_ok true")
        elif not wl.match_page(js, live, up.get("read_back_at"), tolerance_min=JOURNAL_TOLERANCE_MIN):
            fail("G7 read-back: the live page read-back (online_store_url at read_back_at) is not in the journal")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--json", help="also write the findings to this JSON file")
    ap.add_argument("--similarity", type=float, default=0.30,
                    help="warn when two descriptions share more than this share of 5-word sequences")
    ap.add_argument("--journal", help="worklog.jsonl of the run (default: next to the file)")
    ap.add_argument("--selection", help="selection.csv of the run (default: next to the file)")
    ap.add_argument("--example", action="store_true",
                    help="only for the files in examples/: skips the journal gates; refused for any other file")
    a = ap.parse_args()
    data = json.load(open(a.file, encoding="utf-8"))
    products = data.get("products", data if isinstance(data, list) else [])
    run = data.get("run", {}) if isinstance(data, dict) else {}
    out, seen = [], []
    example = a.example and os.path.realpath(a.file).startswith(EXAMPLES_DIR + os.sep)
    if a.example and not example:
        out.append(("FAIL", "(run)", "--example is only for the files in examples/; a real run is always fully checked"))
    js, snaps = None, {}
    if not example:
        base = os.path.dirname(os.path.abspath(a.file))
        jpath = a.journal or os.path.join(base, "worklog.jsonl")
        jerrs, _ = wl.verify(jpath, wl.load_profile(), items=len(products))
        out += [("FAIL", "(run)", x) for x in jerrs]
        entries = wl.read_journal(jpath)
        if entries and "_bad_line" not in entries[-1]:
            js = wl.state(entries)
            snaps = wl.snapshot_texts(jpath, entries)
        else:
            js = {"pages": [], "items": {}, "started": None, "finished": None}
        for key, ent in (("started_at", js.get("started")), ("finished_at", js.get("finished"))):
            t = wl.parse_time(run.get(key))
            if ent is None or t is None or abs(wl.minutes_between(wl.parse_time(ent["at"]), t)) > 2:
                out.append(("FAIL", "(run)", f"run.{key} ({run.get(key)}) does not match the journal "
                                             f"({ent['at'] if ent else 'missing'})"))
        sel = a.selection or os.path.join(base, "selection.csv")
        if not os.path.exists(sel):
            out.append(("FAIL", "(run)", "selection.csv is missing: every candidate needs a row with its risk and decision"))
        else:
            rows = list(csv.DictReader(open(sel, encoding="utf-8")))
            chosen = {r.get("source_sku") for r in rows if (r.get("decision") or "").strip() == "selected"}
            if run.get("candidates_received") and len(rows) != int(run["candidates_received"]):
                out.append(("FAIL", "(run)", f"selection.csv has {len(rows)} rows; run.candidates_received is "
                                             f"{run['candidates_received']} (every candidate needs a row)"))
            for r in rows:
                if not (r.get("reason") or "").strip() or (r.get("decision") or "").strip() not in ("selected", "set_aside"):
                    out.append(("FAIL", "(run)", f"selection.csv row {r.get('source_sku')} needs decision selected/set_aside and a reason"))
                    break
            for pr in products:
                if pr.get("source_sku") not in chosen:
                    out.append(("FAIL", pr.get("handle") or "?", "not marked selected in selection.csv"))
            if not 20 <= len(chosen) <= 25 and len(rows) > 25:
                out.append(("FAIL", "(run)", f"{len(chosen)} products selected (must be 20-25)"))
    for p in products:
        seen.append((p.get("handle") or p.get("title") or "?",) + check_product(p, out))
        if js is not None:
            gate_product(p, out, js, snaps)

    def dupes(idx, label):
        bucket = {}
        for row in seen:
            vals = row[idx] if isinstance(row[idx], list) else [row[idx]]
            for v in vals:
                if v:
                    bucket.setdefault(v.lower(), []).append(row[0])
        for v, names in bucket.items():
            if len(names) > 1:
                out.append(("FAIL", ", ".join(sorted(set(names))), f"duplicate {label} '{v}'"))

    dupes(1, "focus keyword")
    dupes(2, "handle")
    dupes(4, "image file name")
    # SKUs across products (inside one product is checked above)
    owner = {}
    for row in seen:
        for sku in set(x for x in row[5] if x):
            owner.setdefault(sku.lower(), []).append(row[0])
    for sku, names in owner.items():
        if len(names) > 1:
            out.append(("FAIL", ", ".join(sorted(names)), f"SKU '{sku.upper()}' used by more than one product"))
    sh = [(row[0], shingles(row[3])) for row in seen]
    for i in range(len(sh)):
        for j in range(i + 1, len(sh)):
            a_, b_ = sh[i][1], sh[j][1]
            if a_ and b_:
                jac = len(a_ & b_) / len(a_ | b_)
                if jac > a.similarity:
                    out.append(("FAIL" if jac > 0.5 else "WARN", f"{sh[i][0]} / {sh[j][0]}",
                                f"descriptions look alike ({jac:.0%} shared 5-word sequences) — rewrite one"))

    fails = sum(1 for s, _, _ in out if s == "FAIL")
    warns = len(out) - fails
    for sev, who, msg in sorted(out, key=lambda r: (r[1], r[0])):
        print(f"{sev:4}  {who}: {msg}")
    print(f"\n{len(products)} product(s) checked: {fails} FAIL, {warns} WARN")
    if a.json:
        json.dump([{"severity": s, "product": w, "message": m} for s, w, m in out],
                  open(a.json, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    if example and not fails:
        print("example mode: journal, selection and research gates skipped; never valid for a real run")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
