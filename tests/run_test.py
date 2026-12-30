#!/usr/bin/env python3
"""Offline self-test for check_listing.py + worklog.py.

Builds a synthetic run in tests/out/ from the shipped example product (one
selected product, a complete work journal with page snapshots, selection.csv),
checks that it passes, then breaks it the way a rushed or invented run would
and checks that each one is caught. Run it after changing any script:

    python3 tests/run_test.py
"""
import copy
import csv
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "scripts")
OUT = os.path.join(HERE, "out")
sys.path.insert(0, SCRIPTS)
import worklog as wl  # noqa: E402

PROFILE = wl.load_profile()
T0 = datetime.now(timezone.utc).replace(microsecond=0) - timedelta(hours=4)
SUP = "https://www.aliexpress.com/item/1005001234567.html"
FACTORY = "https://detail.1688.com/offer/6543210987.html"
CJ = "https://www.cjdropshipping.com/product/oak-laminate-p-77.html"
LIVE = "https://allfloorever.com/products/12mm-oak-laminate-flooring-natural"


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%SZ")


class Forge:
    def __init__(self, path):
        self.path, self.entries, self.t = path, [], T0

    def add(self, minutes, kind, **f):
        self.t += timedelta(minutes=minutes)
        prev = self.entries[-1]["hash"] if self.entries else wl.GENESIS
        e = {"seq": len(self.entries), "at": iso(self.t), "kind": kind}
        e.update({k: v for k, v in f.items() if v not in (None, "", [])})
        e["prev"] = prev
        e["hash"] = wl.entry_hash(prev, e)
        self.entries.append(e)
        return e

    def save(self):
        with open(self.path, "w", encoding="utf-8") as fh:
            fh.write("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in self.entries))


def snap(text, name):
    src = os.path.join(OUT, "_%s.html" % name)
    open(src, "w", encoding="utf-8").write("<html><body>%s %s</body></html>" % (text, "listing text " * 40))
    s = wl.store_snapshot(os.path.join(OUT, "worklog.jsonl"), src)
    os.remove(src)
    return s


def build(squeeze=1.0):
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    data = json.load(open(os.path.join(ROOT, "examples", "optimized-product.example.json"), encoding="utf-8"))
    p = data["products"][0]
    item = p["source_sku"]
    g = lambda m: m * squeeze  # noqa: E731
    f = Forge(os.path.join(OUT, "worklog.jsonl"))
    f.add(0, "start", skill=PROFILE["skill"], target="allfloorever.com", items=1, profile_sha256=PROFILE["_sha256"])
    for pid, mins, urls in (
            ("P0", 11, ["https://support.google.com/merchants/answer/7052112", "https://rankmath.com/kb/content-analysis-tests-for-product-pages/",
                        "https://shopify.dev/docs/api/admin-graphql/latest/mutations/productSet", "https://support.google.com/merchants/answer/6324350",
                        "https://developers.google.com/search/docs/appearance/structured-data/product"]),
            ("P1", 16, ["https://www.aliexpress.com/item/100500111.html", "https://www.aliexpress.com/item/100500222.html",
                        "https://www.tmdn.org/tmview/", "https://www.cjdropshipping.com/product/a-p-1.html", "https://www.gov.uk/product-safety-for-businesses"]),
            ("P2", 11, ["https://admin.shopify.com/store/allfloorever/products", "https://admin.shopify.com/store/allfloorever/settings/custom_data",
                        "https://allfloorever.com/policies/refund-policy", "https://allfloorever.com/collections/laminate-flooring"])):
        f.add(1, "phase-start", phase=pid)
        for i, u in enumerate(urls):
            f.add(g(mins) / (len(urls) + 1), "page", phase=pid, url=u, found="%s page %d read and noted" % (pid, i))
        f.add(g(mins) / (len(urls) + 1), "phase-end", phase=pid)
    f.add(1, "phase-start", phase="P3")
    f.add(0.2, "item-start", item=item, phase="P3")
    seo = p["seo"]
    seo["keyword_sources"] = [{"url": "https://www.google.co.uk/search?q=oak+laminate+flooring", "what": "autocomplete"},
                              {"url": "https://www.google.co.uk/search?q=oak+laminate+flooring&tbm=shop", "what": "Shopping titles"},
                              {"url": "https://www.amazon.co.uk/s?k=oak+laminate+flooring", "what": "marketplace suggestions"}]
    seo["serp_competitors"] = [{"url": "https://www.flooringsuperstore.co.uk/oak-laminate-12mm", "note": "coverage calculator, thin description"},
                               {"url": "https://www.wickes.co.uk/Oak-Laminate-Flooring/p/123", "note": "strong photos, stuffed title, no AC rating"},
                               {"url": "https://www.bq.co.uk/oak-laminate/p/456", "note": "good spec table, slow page, no size guide"}]
    for k in seo["keyword_sources"] + seo["serp_competitors"]:
        e = f.add(g(0.5), "page", phase="P3", item=item, url=k["url"], found="keyword page: " + (k.get("what") or k.get("note")))
        k["checked_at"] = e["at"]
    lu = p["variants_source"]["looked_up"]
    lu[0].update({"sources": [SUP, FACTORY], "quote": "1380 x 193 mm"})
    lu[1].update({"sources": [CJ], "quote": "27°C"})
    lu[2].update({"sources": [SUP]})
    f.add(g(0.5), "page", phase="P3", item=item, url=SUP, found="plank size and pack data read",
          snapshot=snap("Plank size: 1380 x 193 mm. Coverage 1.48 m2.", "sup"))
    f.add(g(0.5), "page", phase="P3", item=item, url=FACTORY, found="factory listing confirms plank size",
          snapshot=snap("规格 1380 x 193 mm laminate", "fac"))
    f.add(g(0.5), "page", phase="P3", item=item, url=CJ, found="underfloor heating max temperature",
          snapshot=snap("Underfloor heating: max 27°C water-based", "cj"))
    for im in p["images"]:
        im["source_page"] = SUP
        im["source_url"] = "https://ae01.alicdn.com/kf/%s" % im["old_filename"]
    f.add(g(0.5), "item-end", item=item, phase="P3")
    f.add(0.5, "phase-end", phase="P3")
    f.add(1, "phase-start", phase="P4")
    p["upload"]["online_store_url"] = LIVE
    e = f.add(g(4), "page", phase="P4", item=item, url=LIVE, found="live page read back: title, price, images, alt match")
    p["upload"]["read_back_at"] = e["at"]
    f.add(g(3), "phase-end", phase="P4")
    f.add(1, "phase-start", phase="P5")
    for i, u in enumerate([LIVE, LIVE + "?view=mobile", "https://allfloorever.com/collections/laminate-flooring"]):
        f.add(g(3), "page", phase="P5", url=u, found="final shopper look %d, nothing off" % i)
    f.add(g(2), "phase-end", phase="P5")
    f.add(max(1, (125 - (f.t - T0).total_seconds() / 60)) * squeeze, "finish")
    f.save()
    data["run"].update({"started_at": f.entries[0]["at"], "finished_at": f.entries[-1]["at"], "candidates_received": 2, "selected": 1})
    path = os.path.join(OUT, "optimized.json")
    json.dump(data, open(path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    with open(os.path.join(OUT, "selection.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rank", "source_sku", "title", "category", "risk_total", "risk_level", "hard_stop", "top_risks", "finder_score", "decision", "reason"])
        w.writerow([1, item, p["title"], "Laminate", 3, "low", "", "images 1", 44, "selected", "lowest risk"])
        w.writerow([2, "AF-MAT-008", "Anti-fatigue mat", "Mats", "", "high", "medical claim", "claims 3", 39, "set_aside", "health claim"])
    return path, data


def check(path, *extra):
    r = subprocess.run([sys.executable, os.path.join(SCRIPTS, "check_listing.py"), path] + list(extra), capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


def expect(cond, label, out=""):
    print(("PASS " if cond else "FAIL ") + label)
    if not cond:
        print(out[-3000:])
        sys.exit(1)


def main():
    path, data = build()
    code, out = check(path)
    expect(code == 0, "complete honest run passes", out)

    jp = os.path.join(OUT, "worklog.jsonl")
    lines = open(jp, encoding="utf-8").read().splitlines()
    lines[4] = lines[4].replace("read", "Read", 1)
    open(jp, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    code, out = check(path)
    expect(code == 1 and "hash chain broken" in out, "hand-edited journal is rejected", out)

    path, data = build(squeeze=0.1)
    code, out = check(path)
    expect(code == 1 and "floor" in out, "a rushed run fails the floors", out)

    path, data = build()
    d = copy.deepcopy(data)
    d["products"][0]["variants_source"]["looked_up"][0]["quote"] = "1220 x 180 mm"
    json.dump(d, open(path, "w"))
    code, out = check(path)
    expect(code == 1 and "G5" in out, "quote that is not on the saved page is caught", out)

    d = copy.deepcopy(data)
    d["products"][0]["seo"]["serp_competitors"][0]["url"] = "https://www.screwfix.com/p/never-opened/1"
    json.dump(d, open(path, "w"))
    code, out = check(path)
    expect(code == 1 and "G3" in out, "competitor page that was never opened is caught", out)

    d = copy.deepcopy(data)
    d["products"][0]["upload"]["read_back_at"] = iso(T0)
    json.dump(d, open(path, "w"))
    code, out = check(path)
    expect(code == 1 and "G7" in out, "read-back that didn't happen is caught", out)

    json.dump(data, open(path, "w"))
    os.remove(os.path.join(OUT, "selection.csv"))
    code, out = check(path)
    expect(code == 1 and "selection.csv is missing" in out, "missing selection.csv is caught", out)

    code, out = check(path, "--example")
    expect(code == 1 and "only for the files in examples" in out, "--example is refused outside examples/", out)

    code, out = check(os.path.join(ROOT, "examples", "optimized-product.example.json"), "--example")
    expect(code == 0, "shipped example passes in example mode", out)
    print("All tests passed.")


if __name__ == "__main__":
    main()
