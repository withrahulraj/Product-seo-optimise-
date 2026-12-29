# Content playbook — unique, selling copy for every product

The goal: each listing reads as if a specialist wrote it for that one product. Same facts discipline as product-finder: every claim comes from the source record, supplier spec sheet or the product's own photos.

---

## 1. Before writing: the product brief (30 seconds per product)

Answer in your notes:
1. **Who buys it?** (homeowner renovating a kitchen, new parent, gym beginner…)
2. **What job does it do for them?** (survives a wet hallway, keeps a toddler asleep…)
3. **What do they worry about?** (fitting, durability, cleaning, returns) — mine competitor reviews and Q&A.
4. **What makes this one different?** (thicker wear layer, extra pocket, 3 colour temperatures)
5. **Focus keyword + secondary keywords** (from `seo-rank-math.md` §2).

The angle is the answer to 2 + 4 together. It changes the opening, the bullet order and which extra sections you add.

## 2. Keep every listing different

Rotate these choices across the catalogue so no two neighbouring products share a pattern:

| Choice | Options |
|---|---|
| Opening | problem → solution · the scene where it's used · the standout spec · who it's for · the result it gives |
| Bullet lead | benefit-first ("Stays put on stairs — rubber backing") · feature-first ("Rubber backing grips stairs") · question-led for FAQs |
| Subheadings | "Why you'll love it" / "Made for…" / "Built to last" / "In the box" / "How to fit it" — pick what fits, name them for the product |
| Section order | specs before or after the guide; FAQ only where real questions exist |
| Sentence length | mix short and medium; no paragraph over ~60 words |

Hard rules:
- No sentence frame reused across products ("Elevate your space with…" on every listing = template).
- No filler words: "high-quality", "premium", "perfect for everyone", "must-have", "elevate", "game-changer" — replace with the specific fact.
- `scripts/check_listing.py` flags pairs of descriptions that share too many 5-word sequences. Rewrite one of them.

## 3. Product title (= GMC title)

≤150 characters, important words first, matches the page.

| Category | Formula | Example |
|---|---|---|
| Apparel | Brand + Gender + Product type + Material/Style + Colour + Size | `YourBrand Women's Linen Blend Shirt Relaxed Fit White S` |
| Home / furniture / lighting | Brand + Product type + Key feature + Material + Size + Colour | `YourBrand Rattan Pendant Light 40cm Handwoven Natural` |
| Flooring / hard goods | Brand + Product type + Key spec + Size/Quantity + Colour | `All Floorever 12mm Laminate Flooring AC4 Water Resistant Natural Oak 1.48m² Pack` |
| Tech / tools | Brand + Product type + Key spec + Compatibility + Model | `YourBrand Cordless Drill 20V 2 Batteries 13mm Chuck` |

Variant option words (colour/size) go at the end. The **SEO title** is a separate, shorter field (`seo-rank-math.md` §3).

## 4. Description structure (fill `templates/optimized-listing.html`)

1. **Hook** (1–2 sentences): the focus keyword in the first sentence, tied to the angle.
2. **Benefit paragraph(s)** (1–2 short paragraphs): what changes for the buyer, with specific facts.
3. **Key features** — the bullets (§6.1).
4. **Specifications** — the table (§6.2).
5. **Feature guide** and/or **Size guide** when §5 says so.
6. **Care / installation / what's in the box**.
7. **FAQ** (optional).
8. One internal link to the collection or a matching product, where natural.

Length: 200+ words always (Rank Math's product test); 300–600 for most; up to ~1,000 for considered buys (flooring, furniture, tech). GMC truncates at 5,000 characters of plain text — keep the important content first.

## 5. Which extra sections each product needs

| Product type | Bullets | Specs | Feature guide | Size guide | FAQ |
|---|---|---|---|---|---|
| Clothing, shoes | ✓ | ✓ (fabric, fit, care) | – | ✓ (chart + how to measure + fit note) | fit / shrinkage |
| Rings, bracelets, watches | ✓ | ✓ | – | ✓ (ring/wrist size) | sizing, allergies |
| Flooring | ✓ | ✓ | ✓ (wear layer, AC rating, click system, waterproofing) | ✓ (coverage calculator: m² per box, add 10% waste) | underfloor heating, rooms |
| Rugs, bedding, curtains | ✓ | ✓ | – | ✓ (sizes vs room / bed / window) | care |
| Furniture | ✓ | ✓ | ✓ (mechanisms, materials) | ✓ (dimensions diagram/table, doorway fit) | assembly |
| Lighting | ✓ | ✓ | ✓ (colour temp, dimming, IP rating) | dimensions only | bulbs, installation |
| Electronics, tools | ✓ | ✓ | ✓ | – | compatibility, battery |
| Kitchen, home décor | ✓ | ✓ | if it has modes/functions | dimensions/capacity | care |
| Toys, baby | ✓ | ✓ (age, safety marks) | if it has functions | age / size where relevant | safety, cleaning |

### 6.1 Bullet points
- 4–6 bullets, ≤150 characters each, also saved as GMC `product_highlight`.
- Each bullet = one benefit + the fact that proves it: "Water-resistant for 72 hours — safe for kitchens and hallways".
- Order by what the buyer worries about most (from the brief).
- Secondary keywords can live here naturally; never a keyword list.

### 6.2 Specifications
- Two-column table: attribute | value, with units in the store's system (metric for UK/EU, imperial + metric for US where useful).
- Only real values. Group long tables with small headers (Dimensions, Materials, Performance, Care).
- Mirror as GMC `product_detail` items: `section` (General, Dimensions, Materials…), `attribute_name`, `attribute_value`.

### 6.3 Feature guide
3–5 rows: **Feature → What it means → Why it matters to you.** Explain jargon in plain words (AC4 = suitable for busy homes and light commercial use; 2700K = warm, cosy light).

### 6.4 Size guide
- Table in the store's units from the supplier's real measurements; never copy another brand's chart.
- Add "How to measure" (2–4 steps) and a fit note ("Runs small — size up if between sizes" only if reviews or the supplier say so).
- For area products, a coverage note: "1 box covers 1.48 m². Measure the room, add 10% for cuts, round up to whole boxes."

## 7. Language and tone

- Target-country spelling and units (colour/color, m²/sq ft).
- Second person ("you"), active voice, concrete nouns.
- Readability: short sentences, transition words, no walls of text, subheadings every ~150 words.
- Never claim what you cannot prove: no "#1", "best on the market", medical, safety or eco claims without a certificate in the source.
