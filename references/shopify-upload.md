# Shopify upload method

How the agent reads the store, uploads and publishes products, sets images, file names, alt text and GMC fields, and checks the result. Uses the Shopify **GraphQL Admin API** (current stable version; the mutations below exist in 2026-10). Field names can change between API versions: if a mutation is rejected, read the error, look the field up in the schema (`__type` introspection or shopify.dev), and fix it.

---

## 1. Access

- Use the Shopify access the environment gives you: a Shopify connector/tool that runs Admin GraphQL, or a custom-app Admin API token for `https://{store}.myshopify.com/admin/api/{version}/graphql.json` (header `X-Shopify-Access-Token`).
- Scopes: `read_products`, `write_products`, `read_files`, `write_files`, `read_publications`, `write_publications` (and `read_metaobjects` if category metafields reference metaobjects).
- Never ask for, print or store the token. If there is no write access, skip to §8 (CSV fallback).
- Respect rate limits: read `extensions.cost.throttleStatus` and wait when `currentlyAvailable` is low. Batch 5–10 products at a time.

---

## 2. Read the store first

```graphql
# Existing handles, SKUs and conventions (page through with `after`)
query Existing($after: String) {
  products(first: 100, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id handle title vendor productType status tags
      category { id fullName }
      variants(first: 50) { nodes { sku barcode } }
    }
  }
}
```

```graphql
# Metafield definitions on products: Google Shopping fields, category metafields, spec fields the theme shows
query Defs {
  metafieldDefinitions(ownerType: PRODUCT, first: 100) {
    nodes { namespace key name type { name } }
  }
}
```

Also read: `collections(first: 100) { nodes { id handle title } }` and `shop { name primaryDomain { url } currencyCode shopPolicies { type } }`.

Record: handles already taken, SKUs already used, vendor/productType naming style, collections, which GMC metafields exist (§5), missing store policies.

**Matching in `update` mode:** handle first, then SKU of the first variant. List the matched products (count and titles) and get the owner's yes before the first write.

---

## 3. Create or update a product — `productSet`

`productSet` creates a product (or replaces the listed fields of an existing one when you pass `identifier: { id }` or `identifier: { handle }`) with options, variants, files and metafields in one call. Use `synchronous: true` for single products.

```graphql
mutation Upsert($input: ProductSetInput!, $identifier: ProductSetIdentifiers, $synchronous: Boolean!) {
  productSet(input: $input, identifier: $identifier, synchronous: $synchronous) {
    product {
      id handle status
      media(first: 20) { nodes { id alt mediaContentType status ... on MediaImage { image { url } } } }
      variants(first: 50) { nodes { id sku price } }
    }
    userErrors { field message code }
  }
}
```

Variables (shape — fill from `optimized.json`):

```json
{
  "synchronous": true,
  "input": {
    "title": "<product title = GMC title>",
    "handle": "<url handle>",
    "descriptionHtml": "<filled templates/optimized-listing.html>",
    "vendor": "<store brand>",
    "productType": "<product type>",
    "tags": ["<tag>", "<tag>"],
    "status": "ACTIVE",
    "category": "gid://shopify/TaxonomyCategory/<id>",
    "seo": { "title": "<SEO title>", "description": "<meta description>" },
    "productOptions": [
      { "name": "Color", "values": [{ "name": "Natural Oak" }, { "name": "Grey Oak" }] }
    ],
    "files": [
      {
        "originalSource": "<staged-upload resourceUrl of the cleaned .webp>",
        "filename": "12mm-laminate-flooring-natural-oak-room-view-01.webp",
        "alt": "12mm natural oak laminate flooring laid in a bright living room",
        "contentType": "IMAGE"
      }
    ],
    "variants": [
      {
        "optionValues": [{ "optionName": "Color", "name": "Natural Oak" }],
        "sku": "AF-LAM-012-NAT",
        "price": "24.99",
        "barcode": "",
        "inventoryItem": { "cost": "9.80", "measurement": { "weight": { "value": 18.5, "unit": "KILOGRAMS" } } },
        "file": { "originalSource": "<staged-upload resourceUrl of the cleaned .webp>", "filename": "12mm-laminate-flooring-natural-oak-room-view-01.webp", "alt": "12mm natural oak laminate flooring laid in a bright living room", "contentType": "IMAGE" }
      }
    ],
    "metafields": [
      { "namespace": "mm-google-shopping", "key": "condition", "type": "single_line_text_field", "value": "new" }
    ]
  }
}
```

Rules:
- `status` is `ACTIVE` for products that passed the pre-publish check (`listing_status: ready`); then publish them to the sales channels (§3a). Held products (`listing_status: held`) use `DRAFT` and the tags `held`, `pending-image`; live products with a left-out field get the tag `pending-data` (SKILL.md §5). Use `DRAFT` for everything only if the owner asked for drafts.
- `category` takes a Shopify Standard Product Taxonomy ID. Look it up: `taxonomy { categories(search: "laminate flooring", first: 5) { nodes { id fullName } } }`.
- `files[].filename` sets the new file name on upload; the extension must match the real image type. `alt` sets the alt text.
- A file repeated in a variant's `file` is attached to that variant (same `originalSource`).
- In update mode, `productSet` **replaces** list fields you send (variants, options, files, metafields). If you only want to change copy and SEO, use `productUpdate` instead (§4) so variants and media are untouched.
- Check `userErrors`. Media can come back `UPLOADED`/`PROCESSING`; it becomes `READY` shortly after.

## 3a. Publish to the sales channels

`ACTIVE` alone does not put a product on every channel. Read the store's publications once, then publish each ready product to all of them (Online Store, Google & YouTube, Shop… whatever the store has):

```graphql
query Pubs { publications(first: 20) { nodes { id name } } }
```

```graphql
mutation Publish($id: ID!, $input: [PublicationInput!]!) {
  publishablePublish(id: $id, input: $input) {
    publishable { resourcePublicationsCount { count } }
    userErrors { field message }
  }
}
```

`{"id": "gid://shopify/Product/123", "input": [{"publicationId": "gid://shopify/Publication/1"}, {"publicationId": "gid://shopify/Publication/2"}]}`

Then read back: `product(id:) { status onlineStoreUrl resourcePublicationsCount { count } }` — `onlineStoreUrl` is set once it is live on the Online Store. Open that URL once to check the page renders.

Cleaned WebP files are local files: `stagedUploadsCreate` → upload to the returned `url` with its `parameters` → use the returned `resourceUrl` as `originalSource`.

---

## 4. Update copy and SEO only — `productUpdate`

```graphql
mutation CopyOnly($product: ProductUpdateInput!) {
  productUpdate(product: $product) {
    product { id title handle seo { title description } }
    userErrors { field message }
  }
}
```

`{"product": {"id": "gid://shopify/Product/123", "title": "...", "descriptionHtml": "...", "seo": {"title": "...", "description": "..."}, "handle": "..."}}`

Changing the handle of a live product breaks old links: Shopify can create a URL redirect (`urlRedirectCreate(urlRedirect: {path: "/products/old-handle", target: "/products/new-handle"})`). In update mode change a live handle only if the owner agreed, and always add the redirect.

---

## 5. Images on existing products — rename and alt text with `fileUpdate`

```graphql
mutation Rename($files: [FileUpdateInput!]!) {
  fileUpdate(files: $files) {
    files { id alt ... on MediaImage { image { url } } fileStatus }
    userErrors { field message code }
  }
}
```

`{"files": [{"id": "gid://shopify/MediaImage/456", "filename": "oak-laminate-flooring-grey-close-up-02.jpg", "alt": "Close-up of grey oak laminate plank showing the embossed wood grain"}]}`

- The file must be `READY`. The extension must stay the same as the original — so this is for alt text and same-format renames only.
- A cleaned or WebP version is a **new file**: create it with `fileCreate` (new `filename` + `alt`), attach it to the product with `fileUpdate` → `referencesToAdd`, put it in the same position (`productReorderMedia`) and on the same variants, then detach the old media with `fileUpdate` → `referencesToRemove`. Check these field names in the schema for the API version you use. Detaching replaces live images: list them and get the owner's yes first. Never delete files from the store's Files library.
- Get the media ids from `product(id:) { media(first: 50) { nodes { id alt ... on MediaImage { image { url } } } } }`.
- Image order: main image first. Reorder with `productReorderMedia` if needed.

---

## 6. GMC fields in Shopify

Where each GMC attribute lives (details per category in `gmc-fields.md`):

| GMC attribute | Shopify field |
|---|---|
| id | variant id / SKU (the Google & YouTube app builds the offer id) |
| title / description | product `title` / `descriptionHtml` (HTML is stripped for the feed) |
| link / image_link / additional_image_link | handle / media order |
| price / sale_price | variant `price` / `compareAtPrice` (sale when compare-at > price) |
| brand | `vendor` |
| gtin | variant `barcode` |
| mpn, condition, gender, age_group, custom_product, custom labels, google_product_category | Google Shopping metafields (commonly namespace `mm-google-shopping`, keys `mpn`, `condition`, `gender`, `age_group`, `custom_product`, `custom_label_0`…`custom_label_4`, `google_product_category`) — **check `metafieldDefinitions` first** and use the namespace/keys the store's Google channel actually uses |
| color, size, material, pattern, age group, target gender | product **category metafields** (`shopify.color-pattern`, `shopify.size`, `shopify.fabric` … linked to taxonomy metaobjects) and variant option values |
| product_type | `productType` |
| product_highlight / product_detail | bullets and specs in the description; also a spec metafield if the store has one |
| shipping weight | variant `inventoryItem.measurement.weight` |
| unit pricing | variant `unitPriceMeasurement` where the store sells by m², kg, l (EU/CH) |

If a needed metafield definition does not exist, set the value only in a namespace the store's Google channel reads; otherwise list it in the report as "owner to add in Google & YouTube app / Merchant Center".

---

## 7. Read back, then the rest

After the first product:
1. `product(id:) { title handle descriptionHtml seo { title description } status onlineStoreUrl resourcePublicationsCount { count } vendor productType tags category { fullName } media(first: 20) { nodes { alt ... on MediaImage { image { url } } } } variants(first: 50) { nodes { sku price barcode } } metafields(first: 30) { nodes { namespace key value } } }`
2. Compare with `optimized.json` field by field. Check the image URL ends with the new file name, the status is `ACTIVE`, and the product is on every publication (held products: `DRAFT`).
3. The product is live, so if something did not stick, fix it on the product right away, fix the method, then continue in batches of 5–10. Read back each batch.

## 8. CSV fallback (no write access)

Export `shopify-import.csv` with product-finder's Shopify columns (product-finder `references/export-formats.md` §1): use the new `Title`, `URL handle`, `Description` (HTML), `SEO title`, `SEO description`, `Image alt text`, `Status` = `active` and `Published on online store` = `true` (held products: `draft` / `false`), plus the Google Shopping columns. Shopify's CSV import cannot rename image files — say so, and include `image-rename-map.csv` so the names can be fixed before the images are hosted, or later with `fileUpdate`.
