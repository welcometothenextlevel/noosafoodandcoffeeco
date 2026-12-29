/*
  Noosa Food & Coffee Co — product catalogue and shop settings
  ------------------------------------------------------------
  Single source of truth for every product card, the cart and the
  shop structured data (read by _build/build.py at build time).

  - Prices are in AUD cents. An option with a "sku" is sold online;
    an option without one (3kg and 30kg honey) stays enquiry only.
  - The checkout Worker (../noosa-checkout-worker/src/index.js) keeps
    its own copy of the skus, prices and postage rule. If you change a
    price or the postage rule here, change it there too.
  - "page" is the size's own product page and "gtin" its 13 digit barcode
    number (a string, so the leading zero is kept). Both are used by
    _build/build.py for the coffee pages, the schema and merchant-feed.tsv.
  - "comingSoon" (e.g. "January 2027") shows a product with its prices but
    keeps it out of the cart: no Add to cart, and its skus are not sold.
    To put it on sale, add its skus and prices to the checkout Worker first,
    then delete the comingSoon line and rebuild.
*/
window.NFC_SHOP = {
  currency: "AUD",
  freeShippingThreshold: 5500, // cents: free postage from $55 (products subtotal)
  flatShipping: 1700,          // cents: $17 flat rate under the threshold
  country: "AU",
  // Cloudflare Worker URL ending in /checkout, filled in once it is deployed.
  CHECKOUT_ENDPOINT: "https://noosa-checkout.nextdigitalevelch.workers.dev/checkout"
};

window.NFC_PRODUCTS = [
  {
    id: "sunrise-blend",
    name: "Sunrise Blend",
    brand: "Noosa Coffee Co",
    category: "roasted-coffee",
    enquiry: "Roasted coffee",
    description: "Delivers a heavy body, thick crema and an intense milk chocolate, dried fruit and hazelnut note.",
    optionLabel: "Size",
    options: [
      { label: "250g", sku: "sunrise-250", gtin: "0767062003454", page: "coffee/sunrise-blend-250g", price: 1600, image: "./images/shop/sunrise-250g.webp", alt: "Noosa Coffee Co Sunrise Blend roasted coffee beans, 250g bag" },
      { label: "500g", sku: "sunrise-500", gtin: "0767062391896", page: "coffee/sunrise-blend-500g", price: 3000, image: "./images/shop/sunrise-500g.webp", alt: "Noosa Coffee Co Sunrise Blend roasted coffee beans, 500g bag" },
      { label: "1kg", sku: "sunrise-1000", gtin: "0767062003461", page: "coffee/sunrise-blend-1kg", price: 5500, image: "./images/shop/sunrise-1kg.webp", alt: "Noosa Coffee Co Sunrise Blend roasted coffee beans, 1kg bag" }
    ]
  },
  {
    id: "single-origin-brazilian",
    name: "Single Origin Brazilian",
    brand: "Noosa Coffee Co",
    category: "roasted-coffee",
    enquiry: "Roasted coffee",
    description: "Offers crisp lemon and orange acidity together with smooth caramel notes, which linger in a nutty finish.",
    optionLabel: "Size",
    options: [
      { label: "500g", sku: "brazilian-500", gtin: "0767062719386", page: "coffee/single-origin-brazilian-500g", price: 2900, image: "./images/shop/brazilian-500g.webp", alt: "Noosa Coffee Co Single Origin Brazilian Arabica coffee beans, 500g bag" }
    ]
  },
  {
    id: "single-origin-colombian",
    name: "Single Origin Colombian",
    brand: "Noosa Coffee Co",
    category: "roasted-coffee",
    enquiry: "Roasted coffee",
    description: "Offers milk chocolate, brown sugar and citrus notes.",
    optionLabel: "Size",
    options: [
      { label: "500g", sku: "colombian-500", gtin: "0767062719379", page: "coffee/single-origin-colombian-500g", price: 2900, image: "./images/shop/colombian-500g.webp", alt: "Noosa Coffee Co Single Origin Colombian Arabica coffee beans, 500g bag" }
    ]
  },
  {
    id: "decaf-colombian-tumbaga",
    name: "Decaf Colombian Tumbaga",
    brand: "Noosa Coffee Co",
    category: "roasted-coffee",
    enquiry: "Roasted coffee",
    description: "Offers milk chocolate, fruit and caramel notes.",
    optionLabel: "Size",
    options: [
      { label: "500g", sku: "decaf-500", gtin: "0767062418883", page: "coffee/decaf-colombian-tumbaga-500g", price: 3250, image: "./images/shop/decaf-500g.webp", alt: "Noosa Coffee Co Colombia Tumbaga Decaf roasted coffee beans, 500g bag" }
    ]
  },
  {
    id: "raw-honey",
    name: "Pure Raw Honey",
    brand: "Noosa Tropical Farm",
    category: "honey",
    enquiry: "Raw honey",
    description: "Pure raw honey with no preservatives, colourings or additives.",
    optionLabel: "Size",
    options: [
      { label: "500g", sku: "honey-500", price: 1100, image: "./images/shop/honey-500g.webp", alt: "Noosa Tropical Farm pure raw honey, 500g squeeze bottle" },
      { label: "1kg", sku: "honey-1000", price: 1500, image: "./images/shop/honey-1kg.webp", alt: "Noosa Tropical Farm honey, 1kg tub" },
      { label: "3kg" },
      { label: "30kg" }
    ]
  },
  {
    id: "honeycomb",
    name: "Honeycomb",
    brand: "Noosa Tropical Farm",
    category: "honey",
    enquiry: "Honeycomb",
    description: "Honeycomb, packed in 250g tubs.",
    optionLabel: "Size",
    options: [
      // TODO: replace with Nicky's honeycomb photo when it arrives
      { label: "250g tub", sku: "honeycomb-250", price: 1250, image: "./images/shop/honeycomb-250g-temp.webp", alt: "A piece of golden honeycomb beside a wooden honey dipper" }
    ]
  },
  {
    id: "tahitian-vanilla",
    name: "Tahitian A Grade Vanilla Beans",
    brand: "Noosa Spice Co",
    category: "vanilla",
    enquiry: "Vanilla beans",
    comingSoon: "January 2027", // delete this line once the beans can be ordered (see the note at the top)
    description: "Tahitian vanilla beans (Vanilla tahitensis) are plump, dark, aromatic pods prized for a delicate, floral and fruity flavour, often with hints of cherry, caramel and anise.",
    optionLabel: "Size",
    options: [
      // TODO: replace with Nicky's vanilla photos when they arrive (this one is a still from the video)
      { label: "20 beans", sku: "vanilla-20", price: 5500, image: "./images/shop/vanilla-beans-temp.webp", alt: "A bundle of dark Tahitian vanilla beans tied with twine" },
      { label: "250g", sku: "vanilla-250", price: 9500, image: "./images/shop/vanilla-beans-temp.webp", alt: "A bundle of dark Tahitian vanilla beans tied with twine" },
      { label: "500g", sku: "vanilla-500", price: 16500, image: "./images/shop/vanilla-beans-temp.webp", alt: "A bundle of dark Tahitian vanilla beans tied with twine" },
      { label: "1kg", sku: "vanilla-1000", price: 29500, image: "./images/shop/vanilla-beans-temp.webp", alt: "A bundle of dark Tahitian vanilla beans tied with twine" }
    ]
  }
];

/* Options offered in the contact form for the non-product choices. */
window.NFC_ENQUIRY_EXTRA = {
  "Bulk / café order": {
    optionLabel: "Size",
    options: [
      { label: "1kg bags of roasted coffee" },
      { label: "3kg raw honey" },
      { label: "30kg raw honey" }
    ]
  },
  Other: { optionLabel: "Size", options: [] }
};

/* Flat lookup by sku, built once: { "sunrise-250": { sku, name, size, price, image, ... } }
   Products marked comingSoon are left out, so they cannot be added to a cart. */
window.NFC_SKUS = (function () {
  var out = {};
  window.NFC_PRODUCTS.forEach(function (p) {
    if (p.comingSoon) return;
    p.options.forEach(function (o) {
      if (!o.sku) return;
      out[o.sku] = { sku: o.sku, product: p.id, name: p.name, brand: p.brand, size: o.label, price: o.price, image: o.image, alt: o.alt, category: p.category, page: o.page };
    });
  });
  return out;
})();
