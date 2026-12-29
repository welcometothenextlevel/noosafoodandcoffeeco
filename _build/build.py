#!/usr/bin/env python3
"""Builds every page of the Noosa Food & Coffee Co site.

Shared head, header, call to action and footer live here once, so every
page stays consistent. Run from anywhere:  python3 _build/build.py
Output goes to the repo root (index.html, coffee.html, honey.html, shop.html,
wholesale.html, shipping-returns.html, thank-you/index.html, contact.html, 404.html, one page per
coffee size in coffee/, plus sitemap.xml and merchant-feed.tsv). Prices, barcodes and product
page names come from js/products.js (read with node).
All links and asset paths are relative so the site works on GitHub Pages. Templates always
write "./"; pages inside coffee/ get "../" when they are saved (see write_page).

Motion hooks used by js/motion.js (content stays visible without JS):
  data-intro      first-screen element, hidden only while the intro plays
  data-lines      heading made of .ln > .ln__in lines that rise into place
  data-fade       fades and lifts in on scroll
  data-veil       image frame revealed by a sliding veil
  data-parallax   element drifts at its own speed while scrolling
  data-drips      honey drips that lengthen as the section arrives
  data-draw       inline SVG whose strokes draw themselves
  data-rise       size silhouettes that rise from their baseline
  data-stagger    children fade in one after another
  data-pop        small element that scales into place
"""
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://noosafoodandcoffeeco.com.au/"
ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 8h13M9 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
CUR = ' aria-current="page"'
import hashlib
import re
import json


def ver(rel):
    """Short content hash, so browsers fetch the new file after each change."""
    return hashlib.md5((ROOT / rel).read_bytes()).hexdigest()[:8]


def load_catalogue():
    """Read js/products.js with node, so prices in the HTML always match the cart."""
    import subprocess
    code = ("global.window={};require(process.argv[1]);"
            "console.log(JSON.stringify({shop:window.NFC_SHOP,products:window.NFC_PRODUCTS}))")
    out = subprocess.run(["node", "-e", code, str(ROOT / "js" / "products.js")], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


CAT = load_catalogue()
SHOP_CFG = CAT["shop"]


def aud(cents):
    return f"${cents / 100:,.2f}"


FREE_FROM = aud(SHOP_CFG["freeShippingThreshold"]).replace(".00", "")
FLAT = aud(SHOP_CFG["flatShipping"]).replace(".00", "")
PRODUCT_POSTAGE = f"{FLAT} flat rate Australia wide, free on orders of {FREE_FROM} or more. Posted within 2 business days."
POSTAGE_LINE = f"Free postage on orders of {FREE_FROM} and over. {FLAT} flat rate otherwise."


# ---------- Public contact details (footer of every page, shipping and returns) ----------
# A value left empty is left out of the site; with both empty, the returns text links to the
# contact page instead.
CONTACT_EMAIL = "info@noosatropicalfarm.com.au"
CONTACT_PHONE = "+61 458 800 501"  # as it should read, e.g. "0400 000 000"


def tel(phone):
    """0400 000 000 -> tel:+61400000000"""
    digits = "".join(c for c in phone if c.isdigit() or c == "+")
    return "tel:" + ("+61" + digits[1:] if digits.startswith("0") else digits)


CONTACT_LINKS = [x for x in (
    CONTACT_EMAIL and f'<a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>',
    CONTACT_PHONE and f'<a href="{tel(CONTACT_PHONE)}">{CONTACT_PHONE}</a>') if x]


# One entry per coffee size with its own page: the product, the option, the file and its name
COFFEE_PAGES = [
    {"product": prod, "option": o, "file": o["page"] + ".html", "name": f'{prod["name"]} {o["label"]}'}
    for prod in CAT["products"] for o in prod["options"] if o.get("page")
]
BY_FILE = {c["file"]: c for c in COFFEE_PAGES}


# Tahitian vanilla beans (Noosa Spice Co, Nicky 2026-12-29). While js/products.js marks the
# product comingSoon, the site shows its prices without selling it: no cart, no schema offer.
VANILLA = next(p for p in CAT["products"] if p["id"] == "tahitian-vanilla")
VANILLA_SOON = VANILLA.get("comingSoon", "")


def site_url(path):
    """./images/x.webp -> https://.../images/x.webp"""
    return SITE + path.removeprefix("./")


def clean(page):
    """Public URL path for a page file: index.html -> "", coffee.html -> "coffee",
    thank-you/index.html -> "thank-you/"."""
    if page == "index.html":
        return ""
    if page.endswith("/index.html"):
        return page[:-10]
    return page[:-5]


NAV = [("index.html", "Home"), ("coffee.html", "Coffee"), ("honey.html", "Honey"), ("shop.html", "Shop"), ("wholesale.html", "Wholesale"), ("contact.html", "Contact")]


def lines(*parts, tag="h2", cls="h2", id_="", intro=False):
    """Heading split into fixed lines so each can rise from behind a mask."""
    inner = " ".join(f'<span class="ln"><span class="ln__in">{p}</span></span>' for p in parts)
    attrs = f' id="{id_}"' if id_ else ""
    attrs += " data-intro" if intro else ""
    return f'<{tag} class="{cls}"{attrs} data-lines>{inner}</{tag}>'


def drips(seed, count=14, max_len=120, band=True):
    """Honey drips hanging from a band. Positions are fixed at build time."""
    rnd = random.Random(seed)
    out = []
    xs = sorted(rnd.uniform(2, 98) for _ in range(count))
    for x in xs:
        w = rnd.uniform(10, 22)
        h = rnd.uniform(18, max_len)
        drop = rnd.random() < 0.35
        out.append(
            f'<span class="drip" style="left:{x:.1f}%;--w:{w:.0f}px;--h:{h:.0f}px">'
            + ('<i class="drip__drop"></i>' if drop else "")
            + "</span>"
        )
    b = '<span class="drips__band"></span>' if band else ""
    return '<div class="drips" aria-hidden="true" data-drips>' + b + "".join(out) + "</div>"


# Fern from Nicky's leaf pattern: drawn on scroll, then filled (js/motion.js)
FERN = (ROOT / "images" / "fern.svg").read_text().strip()
SPRIG_INLINE = FERN.replace("<svg ", '<svg class="cta__sprig" aria-hidden="true" focusable="false" data-draw ', 1)


NAMES = {"index.html": "Home", "coffee.html": "Coffee", "honey.html": "Honey", "shop.html": "Shop", "wholesale.html": "Wholesale",
         "shipping-returns.html": "Shipping and returns", "contact.html": "Contact",
         **{c["file"]: c["name"] for c in COFFEE_PAGES}}


def product_schema(prod, o, id_, url, **extra):
    return {
        "@type": "Product", "@id": id_,
        "name": f'{prod["name"]} {o["label"]}', "sku": o["sku"], **extra,
        "description": prod["description"],
        "image": site_url(o["image"]),
        "brand": {"@type": "Brand", "name": prod["brand"]},
        "offers": {"@type": "Offer", "price": f'{o["price"] / 100:.2f}', "priceCurrency": "AUD",
                   "availability": "https://schema.org/InStock", "url": url,
                   "seller": {"@id": SITE + "#org"}},
    }


def schema(page):
    """Structured data: who the business is (every page) and where the page sits (breadcrumbs)."""
    org = {
        "@type": "Organization", "@id": SITE + "#org",
        "name": "Noosa Food & Coffee Co", "url": SITE,
        "logo": SITE + "images/og-image.jpg",
        "description": "Coffee roasted in Noosa by Noosa Coffee Co, and pure raw honey and honeycomb from Noosa Tropical Farm.",
        "address": {"@type": "PostalAddress", "addressLocality": "Noosa Heads", "addressRegion": "QLD", "addressCountry": "AU"},
        "areaServed": "AU",
        "brand": [{"@type": "Brand", "name": "Noosa Coffee Co"}, {"@type": "Brand", "name": "Noosa Tropical Farm"}],
    }
    if not VANILLA_SOON:
        org["brand"].append({"@type": "Brand", "name": VANILLA["brand"]})
    graph = [org, {"@type": "WebSite", "@id": SITE + "#site", "name": "Noosa Food & Coffee Co", "url": SITE, "publisher": {"@id": SITE + "#org"}}]
    if page != "index.html":
        trail = [("Home", SITE)]
        if page in BY_FILE:
            trail.append(("Coffee", SITE + "coffee"))
        trail.append((NAMES[page], SITE + clean(page)))
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(trail, 1)]})
    if page in BY_FILE:
        c, url = BY_FILE[page], SITE + clean(page)
        graph.append(product_schema(c["product"], c["option"], url + "#product", url, gtin13=c["option"]["gtin"]))
    if page == "shop.html":
        for prod in CAT["products"]:
            if prod.get("comingSoon"):
                continue  # not on sale yet: no offer
            for o in prod["options"]:
                if not o.get("sku"):
                    continue
                # A coffee's offer points to its own page, honey and vanilla are sold on the shop page
                url = SITE + (o["page"] if o.get("page") else "shop#" + ("vanilla" if prod["category"] == "vanilla" else "honey"))
                graph.append(product_schema(prod, o, SITE + "shop#" + o["sku"], url))
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False) + "</script>"


# Google Analytics 4 (Google tag), on every page, once. Ecommerce events are sent from
# js/main.js (view_item, add_to_cart, view_cart, begin_checkout, purchase).
GA4_ID = "G-VJPW5GGNKB"
GA4_TAG = f"""<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA4_ID}');
</script>"""


def head(title, desc, page):
    url = SITE + clean(page)
    missing = page in ("404.html", "thank-you/index.html")
    if page == "404.html":
        extra = '<base href="/">\n<meta name="robots" content="noindex">'
    elif missing:
        extra = '<meta name="robots" content="noindex">'
    else:
        extra = schema(page)
    if page == "index.html":
        # Google Search Console / Merchant Center verification: never change or remove
        extra += '\n<meta name="google-site-verification" content="N9tycN_c2euW-PCGkNoZECRB9rWfV9nbO_lZdJbVRqs" />'
    if page == "honey.html":
        # The honey films' few rules live in css/film.css and are inlined here, honey page only
        film_css = re.sub(r"/\*.*?\*/\s*", "", (ROOT / "css/film.css").read_text(), flags=re.S).strip()
        extra += f"\n<style>{film_css}</style>"
    og_type, og_img, og_w, og_h, og_alt = (
        "website", SITE + "images/og-image.jpg", 1200, 630, "Noosa Food &amp; Coffee Co logo beside Noosa Coffee Co coffee bags")
    if page in BY_FILE:
        o = BY_FILE[page]["option"]
        og_type, og_img, og_w, og_h, og_alt = "product", site_url(o["image"]), 1400, 1400, o["alt"]
    root = ' data-root="../"' if "/" in page else ""
    return f"""<!doctype html>
<html lang="en-AU"{root}>
<head>
<meta charset="utf-8">
{GA4_TAG}
{extra}
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
{"" if missing else f'<link rel="canonical" href="{url}">'}
<meta name="theme-color" content="#151515">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="Noosa Food &amp; Coffee Co">
<meta property="og:locale" content="en_AU">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta property="og:image:alt" content="{og_alt}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="./favicon.svg" type="image/svg+xml">
<link rel="icon" href="./images/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="./images/apple-touch-icon.png">
<script>
(function (h) {{
  h.classList.add("js");
  // Old links to /coffee.html etc: show the clean URL in the address bar
  if (/\.html$/.test(location.pathname) && history.replaceState) {{
    history.replaceState(null, "", location.pathname.replace(/(index)?\.html$/, "") + location.search + location.hash);
  }}
  if (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  h.classList.add("pre-intro");
  // Internal link: the curtain. Any other arrival (link, typed URL, reload): the logo intro.
  // Back/forward skips it.
  var entering = false, back = false;
  try {{
    entering = sessionStorage.getItem("nfc-t") === "1";
    sessionStorage.removeItem("nfc-t");
    var nav = performance.getEntriesByType("navigation")[0];
    back = !!nav && nav.type === "back_forward";
  }} catch (e) {{}}
  if (entering) h.classList.add("is-entering");
  else if (!back) h.classList.add("has-loader");
}})(document.documentElement);
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400..600&amp;family=Fraunces:opsz,wght,SOFT@9..144,300..500,0..100&amp;display=swap">
<link rel="stylesheet" href="./css/style.css?v={ver('css/style.css')}">
</head>
"""


BAG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4.5 8.5h15l-1.2 11.5H5.7z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/><path d="M8.8 8.5V7a3.2 3.2 0 0 1 6.4 0v1.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
CLOSE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19" stroke="currentColor" stroke-width="1.5"/></svg>'

CART = f"""<div class="cart is-empty" id="cart">
  <div class="cart__overlay" data-cart-close></div>
  <section class="cart__panel" role="dialog" aria-modal="true" aria-labelledby="cart-title">
    <div class="cart__head">
      <h2 class="cart__title" id="cart-title">Your cart</h2>
      <button class="cart__close" type="button" data-cart-close aria-label="Close cart">{CLOSE}</button>
    </div>
    <p class="cart__added" data-cart-added role="status" hidden></p>
    <div class="cart__ship">
      <p data-cart-ship-text>Spend <strong>{aud(SHOP_CFG["freeShippingThreshold"])}</strong> more for free postage</p>
      <div class="cart__bar" aria-hidden="true"><span data-cart-bar></span></div>
    </div>
    <div class="cart__body" data-lenis-prevent>
      <ul class="cart__lines" data-cart-lines></ul>
      <div class="cart__empty">
        <p class="cart__empty-title">Your cart is empty</p>
        <p class="cart__empty-links"><a class="link" href="./shop#coffee">Shop coffee {ARROW}</a><a class="link" href="./shop#honey">Shop honey {ARROW}</a>{"" if VANILLA_SOON else f'<a class="link" href="./shop#vanilla">Shop vanilla {ARROW}</a>'}</p>
      </div>
    </div>
    <div class="cart__foot">
      <dl class="cart__totals">
        <div><dt>Subtotal</dt><dd data-cart-sub>$0.00</dd></div>
        <div><dt>Postage</dt><dd data-cart-post>{aud(SHOP_CFG["flatShipping"])}</dd></div>
        <div class="cart__grand"><dt>Total</dt><dd data-cart-total>$0.00</dd></div>
      </dl>
      <div class="cart__msg" data-cart-msg role="status" hidden>
        <p data-cart-msg-text></p>
        <a class="link" href="./contact">Contact us {ARROW}</a>
      </div>
      <button class="btn btn--lg cart__checkout" type="button" data-checkout><span>Checkout</span> {ARROW}</button>
      <p class="cart__secure">Secure payment by Stripe</p>
    </div>
  </section>
</div>
"""


def header(page):
    links = "".join(f'<a href="./{clean(href)}"{CUR if href == page else ""}>{label}</a>' for href, label in NAV)
    mlinks = "".join(f'<li><a href="./{clean(href)}"{CUR if href == page else ""}>{label}</a></li>' for href, label in NAV)
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<div class="loader" aria-hidden="true">
  <div class="loader__disc"><div class="loader__mark"><img src="./images/logo-light.svg" alt="" width="550" height="557"></div></div>
</div>
<div class="curtain" aria-hidden="true"></div>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="./" aria-label="Noosa Food &amp; Coffee Co, home">
      <img src="./images/logo-light.svg" alt="" width="550" height="557">
    </a>
    <nav class="nav" aria-label="Main">
      {links}
      <a class="btn btn--light-line btn--sm" href="./contact"><span>Enquire</span></a>
    </nav>
    <button class="cart-btn" type="button" data-cart-open aria-controls="cart" aria-expanded="false" aria-label="Cart, empty">
      {BAG}<span class="cart-btn__count" data-cart-count hidden>0</span>
    </button>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu">
      <span class="menu-toggle__label">Menu</span><span class="menu-toggle__icon" aria-hidden="true"></span>
    </button>
  </div>
</header>
<div class="mobile-menu" id="mobile-menu">
  <nav aria-label="Mobile">
    <ul>{mlinks}</ul>
  </nav>
  <div class="mobile-menu__foot">
    <a class="btn btn--light" href="./contact"><span>Contact us</span> {ARROW}</a>
    <p>Noosa Heads, Queensland, Australia</p>
  </div>
</div>
{CART}"""


CTA = f"""
<section class="cta section" aria-labelledby="cta-title">
  {SPRIG_INLINE}
  <div class="wrap cta__grid">
    <div>
      {lines("Tell us what", "you&rsquo;re after.", id_="cta-title", cls="h2 h2--xl")}
      <p class="cta__text" data-fade>Questions, orders or bulk enquiries. Send us a message and we&rsquo;ll get back to you.</p>
    </div>
    <div data-fade>
      <a class="btn btn--lg" href="./contact"><span>Contact us</span> {ARROW}</a>
    </div>
  </div>
</section>
"""


# ---------- Stockists (home, very bottom; Nicky 2026-12-12) ----------
# One row per store: (name shown under the logo, logo file in images/stockists/, logo alt).
# To add a store, add a line here and rebuild. A new chain needs its logo SVG/PNG in images/stockists/.
STOCKISTS = [
    ("Noosa", "iga.svg", "IGA"),
    ("Sunrise Beach", "iga.svg", "IGA"),
    ("Garnet St, Cooroy", "iga.svg", "IGA"),
    ("Cooroy", "iga.svg", "IGA"),
    ("Caloundra", "iga.svg", "IGA"),
    ("Bardon, Brisbane", "iga.svg", "IGA"),
]
STOCKIST_CARDS = "".join(
    f'<li class="stockist" data-fade><img class="stockist__logo" src="./images/stockists/{logo}" alt="{alt}" width="300" height="194" loading="lazy" decoding="async"><span class="stockist__name">{alt} {name}</span></li>'
    for name, logo, alt in STOCKISTS
)
STOCKIST_SECTION = f"""
<section class="stockists" aria-labelledby="stockists-title">
  <div class="wrap">
    <div class="stockists__head">
      {lines("Find us in store", id_="stockists-title")}
      <p data-fade>You can also pick up our products at these stores.</p>
    </div>
    <ul class="stockists__grid" role="list">{STOCKIST_CARDS}</ul>
  </div>
</section>
"""


def footer():
    links = "".join(f'<li><a href="./{clean(href)}">{label}</a></li>' for href, label in NAV + [("shipping-returns.html", "Shipping and returns")])
    contact = "\n        <ul>" + "".join(f"<li>{a}</li>" for a in CONTACT_LINKS) + "</ul>" if CONTACT_LINKS else ""
    return f"""<footer class="site-footer on-dark">
  <div class="footer__band" aria-hidden="true"></div>
  <div class="wrap">
    <div class="footer__grid">
      <div class="footer__brand"><img class="footer__logo" src="./images/logo-light.svg" alt="Noosa Food &amp; Coffee Co" width="550" height="557" loading="lazy"></div>
      <div class="footer__col">
        <h2>Where we are</h2>
        <p>Noosa Heads,<br>Queensland, Australia</p>{contact}
      </div>
      <div class="footer__col">
        <h2>Pages</h2>
        <ul>{links}</ul>
      </div>
      <div class="footer__col">
        <h2>Our labels</h2>
        <ul>
          <li><a class="footer__label" href="./coffee"><img src="./images/noosa-coffee-co.svg" alt="" width="350" height="350" loading="lazy">Noosa Coffee Co</a></li>
          <li><a class="footer__label" href="./honey"><img src="./images/noosa-tropical-farm-honey.svg" alt="" width="350" height="350" loading="lazy">Noosa Tropical Farm</a></li>
          <li><a class="footer__label" href="./shop#vanilla"><img src="./images/noosa-spice-co.svg" alt="" width="350" height="350" loading="lazy">Noosa Spice Co</a></li>
          <li><a class="footer__label" href="./#peanut-butter"><img src="./images/noosa-nut-co.svg" alt="" width="350" height="350" loading="lazy">Noosa Nut Co</a></li>
        </ul>
      </div>
    </div>
    <div class="footer__bottom">
      <p>&copy; <span data-year>2026</span> Noosa Food &amp; Coffee Co</p>
      <p>Website by <a href="https://nextdigitalevel.com">Next Digital Level</a></p>
    </div>
  </div>
</footer>
<script src="./js/products.js?v={ver('js/products.js')}"></script>
<script src="./js/main.js?v={ver('js/main.js')}"></script>
<script src="./js/vendor/gsap.min.js" defer></script>
<script src="./js/vendor/ScrollTrigger.min.js" defer></script>
<script src="./js/vendor/lenis.min.js" defer></script>
<script src="./js/motion.js?v={ver('js/motion.js')}" defer></script>
</body>
</html>
"""


# ---------- Size silhouettes (home) ----------
SIZE_DEFS = """
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <defs>
    <symbol id="s-bag" viewBox="0 0 64 100">
      <path d="M6 12h52v84a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3z" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <path d="M49 12h9v84a3 3 0 0 1-3 3h-6z" fill="#151515"/>
      <path d="M51.5 30c2 2 3 5 2 8M52 52c2.4 1.4 3.4 4 2.6 7M51.6 74c2 2 2.6 4.6 1.8 7" fill="none" stroke="#F7F5F0" stroke-width=".7" opacity=".7"/>
      <rect x="6" y="3" width="52" height="9" rx="1" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <path d="M11 5v5M15 5v5M19 5v5M23 5v5M27 5v5M31 5v5M35 5v5M39 5v5M43 5v5M47 5v5M51 5v5M55 5v5" stroke="#151515" stroke-width=".5" opacity=".45"/>
      <circle cx="27.5" cy="42" r="12" fill="#151515"/>
      <path d="M36 29c3-2 5-1 6 0-2 2-4 3-6 0z" fill="#9BC53D"/>
      <path d="M17 62h21M20 66h15" stroke="#151515" stroke-width="1.6" opacity=".55"/>
    </symbol>
    <symbol id="s-jar" viewBox="0 0 56 78">
      <rect x="9" y="1" width="38" height="13" rx="2" fill="#F2C230" stroke="#151515" stroke-width="1.3"/>
      <rect x="4" y="16" width="48" height="61" rx="7" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <circle cx="28" cy="46" r="15" fill="#151515"/>
      <path d="M22 46h12" stroke="#F2C230" stroke-width="1.6"/>
    </symbol>
    <symbol id="s-tub" viewBox="0 0 96 72">
      <rect x="1" y="1" width="94" height="13" rx="3" fill="#F2C230" stroke="#151515" stroke-width="1.3"/>
      <path d="M6 14h84l-5 54a3 3 0 0 1-3 3H14a3 3 0 0 1-3-3z" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <ellipse cx="48" cy="42" rx="22" ry="14" fill="#151515"/>
      <path d="M40 42h16" stroke="#F2C230" stroke-width="1.6"/>
    </symbol>
    <symbol id="s-pail" viewBox="0 0 120 150">
      <path d="M12 52C10 8 110 8 108 52" fill="none" stroke="#151515" stroke-width="1.3"/>
      <rect x="3" y="30" width="114" height="15" rx="3" fill="#F2C230" stroke="#151515" stroke-width="1.3"/>
      <path d="M8 45h104l-7 100a3 3 0 0 1-3 3H18a3 3 0 0 1-3-3z" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <path d="M10 58h100M14 134h92" stroke="#151515" stroke-width=".8" opacity=".5"/>
      <circle cx="60" cy="96" r="24" fill="#151515"/>
      <path d="M50 96h20" stroke="#F2C230" stroke-width="1.6"/>
    </symbol>
    <symbol id="s-comb" viewBox="0 0 84 48">
      <rect x="1" y="1" width="82" height="9" rx="2" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <path d="M4 10h76l-2 34a3 3 0 0 1-3 3H9a3 3 0 0 1-3-3z" fill="#fff" stroke="#151515" stroke-width="1.3"/>
      <g fill="#F2C230" stroke="#151515" stroke-width=".8">
        <path d="M22 18l6 3.5v7L22 32l-6-3.5v-7z"/><path d="M34 18l6 3.5v7L34 32l-6-3.5v-7z"/><path d="M46 18l6 3.5v7L46 32l-6-3.5v-7z"/><path d="M58 18l6 3.5v7L58 32l-6-3.5v-7z"/>
        <path d="M28 28.5l6 3.5v7l-6 3.5-6-3.5v-7z"/><path d="M40 28.5l6 3.5v7l-6 3.5-6-3.5v-7z"/><path d="M52 28.5l6 3.5v7l-6 3.5-6-3.5v-7z"/>
      </g>
    </symbol>
  </defs>
</svg>
"""


def size(sym, h, ratio, weight, note):
    return (f'<li class="size"><div class="size__fig"><svg style="--h:{h}px;aspect-ratio:{ratio}" aria-hidden="true"><use href="#{sym}"/></svg></div>'
            f'<p class="size__w">{weight}</p><p class="size__t">{note}</p></li>')


NO_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M5 19L19 5" stroke="currentColor" stroke-width="1.5"/></svg>'
HEX_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2l8.66 5v10L12 22l-8.66-5V7z" fill="currentColor"/></svg>'

COFFEE_ALT = "Noosa Coffee Co single origin roasted Arabica coffee beans in a 1kg and a 250g bag, with eucalyptus leaves and roasted beans on a sand backdrop"
HONEY_ALT = "Noosa Tropical Farm raw honey in two 500g jars and a tub with yellow lids, on grey stone"

WHOLESALE_LINE = f"""<p class="bulk-line" data-fade><span>For caf&eacute;s, restaurants and shops:</span> <a class="link" href="./wholesale">wholesale coffee {ARROW}</a></p>"""

COFFEES = [
    ("Sunrise Blend", "Delivers a heavy body, thick crema and an intense milk chocolate, dried fruit and hazelnut note."),
    ("Single Origin Brazilian", "Offers crisp lemon and orange acidity together with smooth caramel notes, which linger in a nutty finish."),
    ("Single Origin Colombian", "Offers milk chocolate, brown sugar and citrus notes."),
    ("Decaf Colombian Tumbaga", "Offers milk chocolate, fruit and caramel notes."),
]
COFFEE_LIST = "".join(
    f'<li class="coffees__item"><h3 class="coffees__name">{n}</h3><p class="coffees__notes">{t}</p></li>' for n, t in COFFEES
)

# Nicky's two honey films (made in Dream render, Dec 2026): an upright jar clip and a wide
# bee-to-jar film. The wide one is trimmed before its baked-in title card; both are cross-faded
# end to start so they loop without a jump. Originals are in images/src/ (gitignored).
# No sound; js/film.js plays each one only while it is on screen and leaves the poster still
# for reduced motion or Save-Data.
PLAY_ICON = '<svg class="film__play" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5v11l9.5-5.5z" fill="currentColor"/></svg>'
PAUSE_ICON = '<svg class="film__pause" viewBox="0 0 14 14" aria-hidden="true"><path d="M3 1.5h3v11H3zM8 1.5h3v11H8z" fill="currentColor"/></svg>'


def film(cls, poster, w, h, label, sources):
    srcs = ""
    for f, m in sources:
        media = f' media="{m}"' if m else ""
        srcs += f'\n              <source src="./video/{f}" type="video/{f.rsplit(".", 1)[1]}"{media}>'
    return f"""<figure class="film film--{cls}" data-film>
          <div class="frame film__frame" data-veil>
            <video class="film__video" muted loop playsinline preload="none" poster="./images/{poster}" width="{w}" height="{h}" aria-label="{label}">{srcs}
            </video>
          </div>
          <button class="film__toggle" type="button" aria-label="Play the video" hidden>{PLAY_ICON}{PAUSE_ICON}</button>
        </figure>"""


HONEY_FILMS = f"""<section class="section films-section" aria-label="Noosa Tropical Farm honey on film">
    <div class="wrap films">
        {film("tall", "honey-jar.webp", 720, 1280, "A bee landing on a 500g jar of Noosa Tropical Farm raw honey on a wooden table",
              [("honey-jar.webm", None), ("honey-jar.mp4", None)])}
        {film("wide", "honey-film.webp", 1280, 720, "A bee on hibiscus and frangipani flowers, then a 500g jar of Noosa Tropical Farm raw honey beside a bowl of honey",
              [("honey-film-960.mp4", "(max-width: 700px)"), ("honey-film.webm", None), ("honey-film.mp4", None)])}
    </div>
    <script src="./js/film.js?v={ver('js/film.js')}" defer></script>
  </section>"""

BIG_PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>'
VIDEO_JS = f'<script src="./js/video.js?v={ver("js/video.js")}" defer></script>'


def voice_video(src, poster, name, secs):
    """A voiceover video: poster and Play button first, sound and captions once it plays."""
    return f"""<div class="cvideo" data-video>
          <video class="cvideo__video" controls preload="none" playsinline poster="./images/{poster}.webp" width="576" height="1024" aria-label="{name} video, {secs} seconds, with voiceover">
            <source src="./video/{src}.mp4" type="video/mp4">
            <track kind="captions" src="./video/{src}.vtt" srclang="en" label="English">
          </video>
          <button class="cvideo__play" type="button" aria-label="Play the {name} video, with sound" hidden>{BIG_PLAY}<span>Play</span><span class="cvideo__len">0:{secs:02d}</span></button>
        </div>"""


# ---------- Tahitian vanilla beans (Noosa Spice Co), home page, above the peanut butter ----------
# Words and prices are Nicky's (2026-12-29); the prices are read from js/products.js. The photos
# are stills from Nicky's video until Nicky's own photos arrive: images/vanilla-beans.webp,
# images/vanilla-video.webp and images/shop/vanilla-beans-temp.webp.
# Nicky's video ends with a bundle of beans and the line "Coming in January 2027" (from 11.9s).
# The beans are on sale, so video/vanilla.mp4 stops just before that, on the close-up.
# Its script tag (VIDEO_JS) comes with the peanut butter section, just below.
VANILLA_PRICES = "".join(
    f'<div><dt>{o["label"]}</dt><dd>{aud(o["price"]).replace(".00", "")}</dd></div>' for o in VANILLA["options"])
VANILLA_VIDEO = voice_video("vanilla", "vanilla-video", "Tahitian vanilla beans", 12)
VANILLA_SECTION = f"""<section class="section nut nut--spice" id="vanilla" aria-labelledby="vanilla-title">
    <div class="wrap nut__grid">
      <div class="nut__text">
        <img class="nut__logo" src="./images/noosa-spice-co.svg" alt="Noosa Spice Co" width="350" height="350" loading="lazy" data-pop>
        {lines("Tahitian", "vanilla beans", id_="vanilla-title", cls="h2 h2--xl")}
        {f'<p class="nut__date" data-fade>Coming {VANILLA_SOON}</p>' if VANILLA_SOON else ""}
        <p data-fade>{VANILLA["description"]}</p>
        <dl class="nut__prices" data-fade>{VANILLA_PRICES}</dl>
        <p data-fade><a class="link" href="./shop#vanilla">{"See it in the shop" if VANILLA_SOON else "Shop vanilla"} {ARROW}</a></p>
      </div>
      <div class="frame nut__photo" data-veil><img src="./images/vanilla-beans.webp" alt="A bundle of dark Tahitian vanilla beans tied with twine, standing on a wooden table" width="864" height="1536" loading="lazy" decoding="async"></div>
      {VANILLA_VIDEO}
    </div>
  </section>"""


# ---------- Peanut butter (Noosa Nut Co), coming June 2027 ----------
# Not on sale yet, so it is not in js/products.js, the shop or merchant-feed.tsv. The words come
# from the jar's label. The video stops before its last line ("Grab Noosa Nut Co Smooth today").
# At launch: put back the full video (images/src/peanut-butter-original.mp4) and add the product.
PEANUT_BUTTER = f"""<section class="section nut" id="peanut-butter" aria-labelledby="nut-title">
    <div class="wrap nut__grid">
      <div class="nut__text">
        <img class="nut__logo" src="./images/noosa-nut-co.svg" alt="Noosa Nut Co" width="350" height="350" loading="lazy" data-pop>
        {lines("Smooth peanut", "butter", id_="nut-title", cls="h2 h2--xl")}
        <p class="nut__date" data-fade>Coming June 2027</p>
        <p data-fade>A new 400g jar from Noosa Nut Co, made in Noosa, Queensland. 5g of protein per serve and no added sugar.</p>
      </div>
      <div class="frame nut__photo" data-veil><img src="./images/peanut-butter-jar.webp" alt="A 400g jar of Noosa Nut Co smooth peanut butter standing on the sand at the beach" width="778" height="1383" loading="lazy" decoding="async"></div>
      {voice_video("peanut-butter", "peanut-butter-video", "Smooth peanut butter", 15)}
    </div>
    {VIDEO_JS}
  </section>"""


INDEX = f"""
<main id="main">
  <section class="hero hero--home on-dark" aria-labelledby="hero-title">
    <h1 class="visually-hidden" id="hero-title">Noosa Food &amp; Coffee Co: coffee roasted in Noosa and raw honey from Noosa</h1>
    <div class="hero__bg frame" data-intro data-veil>
      <img class="parallax-img" src="./images/coffee-beans-hero.webp" alt="" width="1600" height="2409" fetchpriority="high">
      <span class="hero__shade" aria-hidden="true"></span>
    </div>
    <div class="hero__center">
      <img class="hero__logo" src="./images/logo-light.svg" alt="Noosa Food &amp; Coffee Co" width="550" height="557" data-intro data-fade>
      <div class="actions hero__actions" data-intro data-fade>
        <a class="btn btn--light btn--lg" href="./coffee"><span>Our Coffee</span> {ARROW}</a>
        <a class="btn btn--light-line btn--lg" href="./honey"><span>Our Honey</span> {ARROW}</a>
      </div>
    </div>
    <a class="scroll-cue" href="#coffee-title" data-intro data-fade><span>Scroll</span><i aria-hidden="true"></i></a>
  </section>

  <section class="chapter chapter--coffee" aria-labelledby="coffee-title">
    <div class="wrap">
      <div class="coffee-head">
        <div class="coffee-head__title">
          <img class="coffee-head__badge" src="./images/noosa-coffee-co.svg" alt="Noosa Coffee Co" width="350" height="350" loading="lazy" data-pop>
          <div>
            <p class="label" data-fade>Noosa Coffee Co</p>
            {lines("Our coffee", id_="coffee-title", cls="h2 h2--xl")}
          </div>
        </div>
        <p data-fade><a class="link" href="./shop#coffee">Shop coffee {ARROW}</a></p>
      </div>
      <ul class="coffees" data-stagger>{COFFEE_LIST}</ul>
      {WHOLESALE_LINE}
    </div>
  </section>

  <section class="chapter chapter--honey on-dark" aria-labelledby="honey-title">
    {drips(11)}
    <div class="wrap chapter__grid">
      <div class="chapter__body">
        <p class="label" data-fade>Noosa Tropical Farm</p>
        {lines("Our honey", id_="honey-title", cls="h2 h2--xl")}
        <p data-fade>Pure raw honey in 500g, 1kg, 3kg and 30kg. Also honeycomb, packed in 250g tubs.</p>
        <ul class="nothing" data-stagger>
          <li>{NO_ICON}No preservatives</li>
          <li>{NO_ICON}No colourings</li>
          <li>{NO_ICON}No additives</li>
        </ul>
        <p data-fade><a class="link link--honey" href="./shop#honey">Shop honey {ARROW}</a></p>
      </div>
      <div class="chapter__media chapter__media--honey">
        <img class="honey-badge honey-badge--chapter" src="./images/noosa-tropical-farm-honey.svg" alt="Noosa Tropical Farm Honey" width="350" height="350" loading="lazy" data-pop>
        <div class="frame frame--honey" data-veil><img src="./images/honey.webp" alt="{HONEY_ALT}" width="683" height="1024" loading="lazy" decoding="async"></div>
        <div class="inset" data-parallax="-.18"><div class="frame" data-veil><img src="./images/honeycomb.webp" alt="Golden honeycomb on a wooden board" width="683" height="670" loading="lazy" decoding="async"></div></div>
      </div>
    </div>
  </section>

  {VANILLA_SECTION}

  {PEANUT_BUTTER}

  <figure class="place">
    <div class="place__frame"><img class="place__img" src="./images/noosa-headland.webp" alt="Noosa Heads coastline with the headland, beach and clear water on a sunny day" width="1600" height="1082" loading="lazy" decoding="async"></div>
    <figcaption class="place__note" data-fade><strong>Noosa Heads, Queensland</strong>Home of Noosa Food &amp; Coffee Co, where our coffee is roasted and where our honey is sourced.</figcaption>
  </figure>
{CTA}
{STOCKIST_SECTION}
</main>
"""


# ---------- Coffee videos ----------
# Nicky's four AI-made voiceover videos (Dec 2026), one per coffee. They have sound, so they
# never autoplay: js/video.js shows a play button that starts them with sound, and playing
# one pauses the others. Captions (video/*.vtt) were written from the voiceover.
# Originals are in images/src/ (gitignored). product id -> (file stem, seconds, 500g page)
COFFEE_VIDEOS = {
    "sunrise-blend": ("sunrise", 15, "coffee/sunrise-blend-500g"),
    "single-origin-brazilian": ("brazilian", 20, "coffee/single-origin-brazilian-500g"),
    "single-origin-colombian": ("colombian", 15, "coffee/single-origin-colombian-500g"),
    "decaf-colombian-tumbaga": ("decaf", 20, "coffee/decaf-colombian-tumbaga-500g"),
}
def coffee_video(pid, name):
    stem, secs, _ = COFFEE_VIDEOS[pid]
    return voice_video(f"coffee-{stem}", f"coffee-video-{stem}", name, secs)


def coffee_watch(prod):
    """Product page block under the buy section."""
    secs = COFFEE_VIDEOS[prod["id"]][1]
    return f"""
  <section class="coffee-watch" aria-labelledby="watch-title">
    <div class="wrap coffee-watch__grid">
      <div class="coffee-watch__text">
        <h2 class="h2" id="watch-title" data-fade>{prod["name"]} in {secs} seconds</h2>
        <p data-fade>A short video with sound. Captions are in the player.</p>
      </div>
      {coffee_video(prod["id"], prod["name"])}
    </div>
    {VIDEO_JS}
  </section>"""


def coffee_videos_section():
    items = ""
    for prod in CAT["products"]:
        if prod["id"] not in COFFEE_VIDEOS:
            continue
        stem, secs, page = COFFEE_VIDEOS[prod["id"]]
        items += f"""
      <li class="cvideos__item">
        {coffee_video(prod["id"], prod["name"])}
        <p class="cvideos__name"><a class="link" href="./{page}">{prod["name"]} {ARROW}</a><span>{secs} sec</span></p>
      </li>"""
    return f"""<section class="section coffee-videos" aria-labelledby="videos-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Watch our coffees", id_="videos-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>Short videos with sound and captions, one for each coffee.</p>
      </div>
      <ul class="cvideos">{items}
      </ul>
    </div>
    {VIDEO_JS}
  </section>"""


COFFEE = f"""
<main id="main">
  <section class="section section--first" id="roasted" aria-labelledby="page-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Roasted coffee", tag="h1", cls="h2 h2--xl", id_="page-title", intro=True)}
        <p class="lede" data-intro data-fade>Choose a size and add it to your cart. {POSTAGE_LINE}</p>
      </div>
      <div class="cards cards--2" data-products="sunrise-blend,single-origin-brazilian,single-origin-colombian,decaf-colombian-tumbaga">
        <noscript><p>Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.</p></noscript>
      </div>
      {WHOLESALE_LINE}
    </div>
  </section>

  {coffee_videos_section()}
{CTA}
</main>
"""

BULK_LINE = f"""<p class="bulk-line" data-fade><span>Bulk sizes (3kg and 30kg):</span> <a class="link" href="./contact?product=raw-honey">send an enquiry {ARROW}</a></p>"""

HONEY = f"""
<main id="main">
  <section class="honey-hero on-dark" aria-labelledby="page-title">
    <div class="honey-hero__grid">
      <div class="honey-hero__text">
        <p class="label" data-intro data-fade>Noosa Tropical Farm</p>
        {lines("Pure raw honey,", "with nothing added", tag="h1", cls="h1", id_="page-title", intro=True)}
        <p class="lede" data-intro data-fade>Raw honey from Noosa Tropical Farm, in 500g, 1kg, 3kg and 30kg. Also honeycomb, packed in 250g tubs.</p>
        <div class="actions" data-intro data-fade>
          <a class="btn btn--honey" href="#honey"><span>Shop honey</span> {ARROW}</a>
          <a class="btn btn--light-line" href="./contact?product=raw-honey"><span>Bulk enquiry</span></a>
        </div>
      </div>
      <figure class="honey-hero__media" data-intro>
        <div class="frame" data-veil><img class="parallax-img" src="./images/honey.webp" alt="{HONEY_ALT}" width="683" height="1024" fetchpriority="high"></div>
        <img class="honey-badge honey-badge--hero" src="./images/noosa-tropical-farm-honey.svg" alt="Noosa Tropical Farm Honey" width="350" height="350" data-pop>
      </figure>
    </div>
  </section>

  <section class="label-strip" aria-label="What is in the jar">
    <div class="wrap">
      <ul data-stagger>
        <li>{NO_ICON}No preservatives</li>
        <li>{NO_ICON}No colourings</li>
        <li>{NO_ICON}No additives</li>
        <li>{HEX_ICON}Pure raw honey</li>
      </ul>
    </div>
    {drips(5, count=18, max_len=150, band=False)}
  </section>

  <section class="section section--after-drips" id="honey" aria-labelledby="honey-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Honey and honeycomb", id_="honey-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>Choose a size and add it to your cart. {POSTAGE_LINE}</p>
      </div>
      <div class="cards cards--2 cards--honey" data-products="raw-honey,honeycomb">
        <noscript><p>Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.</p></noscript>
      </div>
      {BULK_LINE}
    </div>
  </section>

  {HONEY_FILMS}
{CTA}
</main>
"""

CONTACT = f"""
<main id="main">
  <section class="contact" aria-labelledby="page-title">
    <div class="wrap contact__grid">
      <div class="contact__aside">
        {lines("Get in touch", tag="h1", cls="h1", id_="page-title", intro=True)}
        <p class="lede" data-intro data-fade>Questions, orders or bulk enquiries, send us a message and we&rsquo;ll get back to you.</p>
        <div class="contact__place" data-intro data-fade>
          <span>Location</span>
          <strong>Noosa Heads, Queensland, Australia</strong>
        </div>
        <div class="frame frame--contact" data-veil><img src="./images/eucalyptus.webp" alt="Sprigs of round eucalyptus leaves against a pale background" width="1200" height="800" loading="lazy" decoding="async"></div>
      </div>

      <div data-intro data-fade>
        <!-- Enquiries go to Formspree form xeagdwgd (Next Digital Level account), which emails them on. -->
        <form class="form" id="enquiry-form" action="https://formspree.io/f/xeagdwgd" method="POST" novalidate>
          <input type="hidden" name="_subject" value="New enquiry from the Noosa Food &amp; Coffee Co website">
          <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
          <div class="form__row form__row--2">
            <div class="field">
              <label for="name">Name</label>
              <input id="name" name="name" type="text" autocomplete="name" required>
              <span class="field__error">Please add your name.</span>
            </div>
            <div class="field">
              <label for="email">Email</label>
              <input id="email" name="email" type="email" autocomplete="email" required>
              <span class="field__error">Please add a valid email address.</span>
            </div>
          </div>
          <div class="field">
            <label for="phone">Phone <small>(optional)</small></label>
            <input id="phone" name="phone" type="tel" autocomplete="tel" inputmode="tel">
          </div>
          <div class="form__row form__row--2">
            <div class="field">
              <label for="product">Product</label>
              <select id="product" name="product" required>
                <option value="">Choose a product</option>
                <option>Roasted coffee</option>
                <option>Raw honey</option>
                <option>Honeycomb</option>
                <option>{VANILLA["enquiry"]}</option>
                <option>Bulk / café order</option>
                <option>Other</option>
              </select>
              <span class="field__error">Please choose a product.</span>
            </div>
            <div class="field">
              <label for="size">Size <small>(optional)</small></label>
              <select id="size" name="size">
                <option value="">Not sure yet</option>
              </select>
            </div>
          </div>
          <div class="field">
            <label for="message">Message</label>
            <textarea id="message" name="message" rows="6" required></textarea>
            <span class="field__error">Please add a short message.</span>
          </div>
          <div class="form__foot">
            <button class="btn btn--lg" type="submit"><span>Send enquiry</span> {ARROW}</button>
            <p class="form__status" role="status" aria-live="polite"></p>
          </div>
        </form>

        <div class="success" id="form-success" tabindex="-1" hidden>
          <span class="success__tick"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></span>
          <h2 class="h3">Thanks, your message is on its way.</h2>
          <p>We&rsquo;ve got your enquiry and we&rsquo;ll get back to you by email.</p>
          <p><a class="link" href="./" style="color:var(--paper)">Back to the home page {ARROW}</a></p>
        </div>
      </div>
    </div>
  </section>
</main>
"""

# Vanilla row: the card (js/main.js), the video and, until it is on sale, an enquiry card
VANILLA_PRICE_LINE = ", ".join(f'{o["label"]} {aud(o["price"]).replace(".00", "")}' for o in VANILLA["options"])
SHOP_VANILLA_SOON = f"""
        <aside class="bulk-card" aria-labelledby="vanilla-soon-title" data-fade>
          <img class="bulk-card__badge" src="./images/noosa-spice-co.svg" alt="" width="350" height="350" loading="lazy">
          <h3 class="bulk-card__title" id="vanilla-soon-title">Coming {VANILLA_SOON}</h3>
          <p>Our Tahitian vanilla beans aren&rsquo;t sold online yet. Send us an enquiry and we&rsquo;ll get back to you.</p>
          <p><a class="link" href="./contact?product=tahitian-vanilla">Send an enquiry {ARROW}</a></p>
        </aside>"""
SHOP_VANILLA = f"""<section class="section shop-section shop-section--vanilla" id="vanilla" aria-labelledby="vanilla-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Vanilla", id_="vanilla-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>A grade Tahitian vanilla beans from Noosa Spice Co.</p>
      </div>
      <div class="shop-honey shop-vanilla">
        <div class="cards" data-products="tahitian-vanilla">
          <noscript><p>{f"{VANILLA['name']}: {VANILLA_PRICE_LINE}. Coming {VANILLA_SOON}." if VANILLA_SOON else 'Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.'}</p></noscript>
        </div>
        {VANILLA_VIDEO}{SHOP_VANILLA_SOON if VANILLA_SOON else ""}
      </div>
    </div>
    {VIDEO_JS}
  </section>"""

# Third button in the shop's hero, once the vanilla is on sale
SHOP_VANILLA_BTN = "" if VANILLA_SOON else f'\n          <a class="btn btn--line" href="#vanilla"><span>Shop vanilla</span> {ARROW}</a>'

SHOP = f"""
<main id="main">
  <section class="page-hero page-hero--shop" aria-labelledby="page-title">
    <div class="wrap page-hero__grid">
      <div class="page-hero__text">
        {lines("Shop", tag="h1", cls="h1", id_="page-title", intro=True)}
        <p class="lede" data-intro data-fade>Coffee roasted in Noosa and raw honey from Noosa Tropical Farm, delivered Australia wide.</p>
        <p class="ship-note" data-intro data-fade>{POSTAGE_LINE}</p>
        <div class="actions" data-intro data-fade>
          <a class="btn" href="#coffee"><span>Shop coffee</span> {ARROW}</a>
          <a class="btn btn--line" href="#honey"><span>Shop honey</span> {ARROW}</a>{SHOP_VANILLA_BTN}
        </div>
      </div>
      <figure class="page-hero__media" data-intro data-parallax="-.06">
        <div class="frame" data-veil><img src="./images/coffee-bags.webp" alt="{COFFEE_ALT}" width="683" height="738" fetchpriority="high"></div>
        <img class="page-hero__badge" src="./images/noosa-coffee-co.svg" alt="Noosa Coffee Co" width="350" height="350" data-pop>
      </figure>
    </div>
  </section>

  <section class="section shop-section" id="coffee" aria-labelledby="coffee-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Coffee", id_="coffee-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>Arabica beans, roasted in Noosa by Noosa Coffee Co.</p>
      </div>
      <div class="cards cards--4" data-products="sunrise-blend,single-origin-brazilian,single-origin-colombian,decaf-colombian-tumbaga">
        <noscript><p>Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.</p></noscript>
      </div>
    </div>
  </section>

  <section class="section shop-section shop-section--honey" id="honey" aria-labelledby="honey-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Honey", id_="honey-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>Pure raw honey from Noosa Tropical Farm. No preservatives, no colourings, no additives.</p>
      </div>
      <div class="shop-honey">
        <div class="cards cards--honey" data-products="raw-honey,honeycomb">
          <noscript><p>Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.</p></noscript>
        </div>
        <aside class="bulk-card" aria-labelledby="bulk-title" data-fade>
          <img class="bulk-card__badge honey-badge" src="./images/noosa-tropical-farm-honey.svg" alt="" width="350" height="350" loading="lazy">
          <h3 class="bulk-card__title" id="bulk-title">Bulk sizes (3kg and 30kg)</h3>
          <p>Our 3kg and 30kg raw honey isn&rsquo;t sold online. Send us an enquiry and we&rsquo;ll get back to you.</p>
          <p><a class="link" href="./contact?product=raw-honey">Send an enquiry {ARROW}</a></p>
        </aside>
      </div>
    </div>
  </section>

  {SHOP_VANILLA}

  <section class="section delivery" id="delivery" aria-labelledby="delivery-title">
    <div class="wrap delivery__grid">
      {lines("Delivery", id_="delivery-title", cls="h2 h2--xl")}
      <dl class="spec" data-fade>
        <div><dt>Where we deliver</dt><dd>Australia wide.</dd></div>
        <div><dt>Postage</dt><dd>{POSTAGE_LINE}</dd></div>
        <div><dt>Questions about an order?</dt><dd><a class="link" href="./contact">Contact us {ARROW}</a></dd></div>
      </dl>
      <!-- TODO: refund policy text from Nicky -->
    </div>
  </section>
</main>
"""

THANKS = f"""
<main id="main">
  <section class="contact thanks" aria-labelledby="page-title">
    <div class="wrap">
      <div class="success is-shown thanks__box" data-clear-cart data-purchase>
        <span class="success__tick"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></span>
        <h1 class="h2" id="page-title">Thank you for your order.</h1>
        <p>You&rsquo;ll receive an email confirmation from Stripe with your receipt, and we&rsquo;ll be in touch when your order is on its way.</p>
        <p><a class="btn btn--light" href="./shop"><span>Back to the shop</span> {ARROW}</a></p>
      </div>
    </div>
  </section>
</main>
"""

PAGES = {
    "index.html": ("Noosa Roasted Coffee &amp; Raw Honey | Noosa Food &amp; Coffee Co",
                   "Sunrise Blend and single origin coffees roasted in Noosa, and pure raw honey and honeycomb sourced from Noosa, Queensland.",
                   INDEX),
    "coffee.html": ("Roasted Coffee from Noosa | Noosa Coffee Co",
                    "Sunrise Blend, Single Origin Brazilian, Single Origin Colombian and Decaf Colombian Tumbaga, roasted in Noosa by Noosa Coffee Co. 250g, 500g and 1kg bags from $16. Order online, free postage on orders of $55 and over.",
                    COFFEE),
    "honey.html": ("Pure Raw Honey &amp; Honeycomb | Noosa Tropical Farm",
                   "Pure raw honey with no preservatives, colourings or additives, from $11 for 500g, and honeycomb in 250g tubs. Order online with free postage on orders of $55 and over, or enquire about 3kg and 30kg.",
                   HONEY),
    "shop.html": ("Shop Coffee &amp; Honey Online | Noosa Food &amp; Coffee Co",
                  "Buy Noosa Coffee Co roasted coffee and Noosa Tropical Farm raw honey and honeycomb online. Delivered Australia wide, free postage on orders of $55 and over.",
                  SHOP),
    # Stripe's success_url: /thank-you/?session_id={CHECKOUT_SESSION_ID}. Not in the nav or sitemap.
    "thank-you/index.html": ("Thank you for your order | Noosa Food &amp; Coffee Co",
                             "Thank you for your order.",
                             THANKS),
    "contact.html": ("Contact &amp; Enquiries | Noosa Food &amp; Coffee Co",
                     "Questions, orders or bulk and café enquiries for roasted coffee, raw honey and honeycomb. Noosa Heads, Queensland, Australia.",
                     CONTACT),
}

NOT_FOUND = f"""
<main id="main">
  <section class="contact" aria-labelledby="page-title">
    <div class="wrap">
      {lines("Page not found", tag="h1", cls="h1", id_="page-title", intro=True)}
      <p class="lede" data-intro data-fade>That page doesn&rsquo;t exist, or it has moved.</p>
      <p data-intro data-fade><a class="btn btn--lg" href="./"><span>Back to the home page</span> {ARROW}</a></p>
    </div>
  </section>
</main>
"""
PAGES["404.html"] = ("Page not found | Noosa Food &amp; Coffee Co", "This page doesn&rsquo;t exist.", NOT_FOUND)

# ---------- One page per coffee size ----------
MINUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10" stroke="currentColor" stroke-width="1.5"/></svg>'
PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M8 3v10" stroke="currentColor" stroke-width="1.5"/></svg>'


def stepper(label):
    """Same markup as stepper() in js/main.js, which runs it."""
    return (f'<div class="qty"><button class="qty__btn" type="button" data-step="-1" aria-label="Decrease {label}">{MINUS}</button>'
            f'<input class="qty__input" type="number" inputmode="numeric" min="1" max="20" value="1" aria-label="{label}">'
            f'<button class="qty__btn" type="button" data-step="1" aria-label="Increase {label}">{PLUS}</button></div>')


def product_page(c):
    prod, o = c["product"], c["option"]
    sizes = [x for x in COFFEE_PAGES if x["product"] is prod]
    if len(sizes) > 1:
        pills = "".join(
            f'<li class="pill"><span aria-current="true">{x["option"]["label"]}</span></li>' if x is c else
            f'<li class="pill"><a href="./{clean(x["file"])}">{x["option"]["label"]}</a></li>' for x in sizes)
        size = f'<nav class="product__sizes" aria-labelledby="sizes-label"><p id="sizes-label">Size</p><ul class="pills">{pills}</ul></nav>'
    else:
        size = f'<p class="card__size">{o["label"]}</p>'
    return f"""
<main id="main">
  <section class="product" aria-labelledby="page-title">
    <div class="wrap product__grid">
      <div class="product__media" data-intro>
        <div class="frame" data-veil><img src="{o["image"]}" alt="{o["alt"]}" width="1400" height="1400" fetchpriority="high"></div>
      </div>
      <div class="product__info" data-product="{prod["id"]}" data-intro data-fade>
        <p class="card__brand">{prod["brand"]}</p>
        <h1 class="product__title" id="page-title">{prod["name"]} {o["label"]}</h1>
        <p class="product__price">{aud(o["price"])}</p>
        <p class="product__desc">{prod["description"]}</p>
        {size}
        <div class="product__buy" data-sku="{o["sku"]}">
          {stepper("quantity of " + c["name"])}
          <button class="btn card__add" type="button" data-add><span>Add to cart</span></button>
        </div>
        <noscript><p>Online ordering needs JavaScript. You can also <a href="./contact">send us an enquiry</a>.</p></noscript>
        <p class="product__post">{PRODUCT_POSTAGE}</p>
        <p class="product__links"><a class="link" href="./coffee">All our coffee {ARROW}</a><a class="link" href="./shop">Back to the shop {ARROW}</a></p>
      </div>
    </div>
  </section>
{coffee_watch(prod) if prod["id"] in COFFEE_VIDEOS else ""}
{CTA}
</main>
"""


def short(c):
    return aud(c["option"]["price"]).replace(".00", "")


PRODUCT_DESC = {
    "sunrise-250": "Sunrise Blend coffee beans, 250g for {p}. Heavy body, thick crema and milk chocolate, dried fruit and hazelnut notes. Roasted in Noosa.",
    "sunrise-500": "Buy the 500g bag of Sunrise Blend for {p}. Coffee beans roasted in Noosa, with a heavy body, thick crema and milk chocolate, dried fruit and hazelnut notes.",
    "sunrise-1000": "Sunrise Blend in the 1kg bag, {p}. Roasted in Noosa by Noosa Coffee Co: heavy body, thick crema and milk chocolate, dried fruit and hazelnut notes.",
    "brazilian-500": "Single origin Brazilian Arabica coffee beans, 500g for {p}. Crisp lemon and orange acidity, smooth caramel notes and a nutty finish. Roasted in Noosa.",
    "colombian-500": "Single origin Colombian Arabica coffee beans, 500g for {p}. Milk chocolate, brown sugar and citrus notes. Roasted in Noosa by Noosa Coffee Co.",
    "decaf-500": "Decaf Colombian Tumbaga coffee beans, 500g for {p}. Milk chocolate, fruit and caramel notes. Roasted in Noosa by Noosa Coffee Co.",
}
for c in COFFEE_PAGES:
    PAGES[c["file"]] = (f'{c["name"]} Coffee Beans | Noosa Coffee Co', PRODUCT_DESC[c["option"]["sku"]].format(p=short(c)), product_page(c))


# ---------- Wholesale (coffee only) ----------
COFFEE_PRODUCTS = [p for p in CAT["products"] if p["category"] == "roasted-coffee"]


def bag(prod):
    """The 500g photo, the one size every coffee comes in."""
    return next(o for o in prod["options"] if o["label"] == "500g")


WHOLESALE_CARDS = "".join(
    f'<li class="card card--bag"><div class="card__media frame" data-veil><img src="{bag(p)["image"]}" alt="{bag(p)["alt"]}" width="1400" height="1400" loading="lazy" decoding="async"></div>'
    f'<div class="card__body"><h3 class="card__title">{p["name"]}</h3><p class="card__desc">{p["description"]}</p></div></li>'
    for p in COFFEE_PRODUCTS)
WHOLESALE_CHECKS = "".join(
    f'<label class="pill"><input type="checkbox" name="coffees" value="{p["name"]}"><span>{p["name"]}</span></label>' for p in COFFEE_PRODUCTS)

WHOLESALE = f"""
<main id="main">
  <section class="page-hero page-hero--shop" aria-labelledby="page-title">
    <div class="wrap page-hero__grid">
      <div class="page-hero__text">
        {lines("A Sunshine Coast", "coffee roaster for", "your caf&eacute; or shop", tag="h1", cls="h1 h1--wholesale", id_="page-title", intro=True)}
        <p class="lede" data-intro data-fade>Coffee for caf&eacute;s, restaurants and shops, roasted in Noosa by Noosa Coffee Co. There is no minimum order, and we deliver from Gympie to Brisbane.</p>
        <div class="actions" data-intro data-fade>
          <a class="btn" href="#enquiry"><span>Ask for prices</span> {ARROW}</a>
          <a class="btn btn--line" href="#coffees"><span>See the coffees</span></a>
        </div>
      </div>
      <figure class="page-hero__media" data-intro data-parallax="-.06">
        <div class="frame" data-veil><img src="./images/coffee-beans-wholesale.webp" alt="Roasted coffee beans" width="1100" height="1188" fetchpriority="high"></div>
        <img class="page-hero__badge" src="./images/noosa-coffee-co.svg" alt="Noosa Coffee Co" width="350" height="350" data-pop>
      </figure>
    </div>
  </section>

  <section class="section" id="coffees" aria-labelledby="coffees-title">
    <div class="wrap">
      <div class="section-head">
        {lines("Four coffees", id_="coffees-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>All roasted in Noosa by Noosa Coffee Co.</p>
      </div>
      <ul class="cards cards--4" role="list">{WHOLESALE_CARDS}</ul>
    </div>
  </section>

  <section class="section steps" aria-labelledby="steps-title">
    <div class="wrap">
      {lines("How it works", id_="steps-title", cls="h2 h2--xl")}
      <ol class="coffees steps__list" data-stagger>
        <li class="coffees__item"><h3 class="coffees__name">1. Send an enquiry</h3><p class="coffees__notes">Tell us about your business and which coffees you&rsquo;d like.</p></li>
        <li class="coffees__item"><h3 class="coffees__name">2. Get your prices</h3><p class="coffees__notes">We reply with wholesale prices for your order.</p></li>
        <li class="coffees__item"><h3 class="coffees__name">3. We deliver</h3><p class="coffees__notes">Your coffee comes to you, anywhere from Gympie to Brisbane.</p></li>
      </ol>
    </div>
  </section>

  <section class="section" aria-labelledby="area-title">
    <div class="wrap delivery__grid">
      {lines("Where we deliver", id_="area-title", cls="h2 h2--xl")}
      <div class="area" data-fade>
        <p class="area__text">We deliver wholesale coffee from Gympie to Brisbane, including Noosa and the Sunshine Coast.</p>
        <p><a class="link" href="#enquiry">Ask about your suburb {ARROW}</a></p>
      </div>
    </div>
  </section>

  <section class="stockists stockists--wholesale" aria-labelledby="stockists-title">
    <div class="wrap">
      <div class="stockists__head">
        {lines("Stocked at", id_="stockists-title")}
        <p data-fade>Our coffee is already on the shelves in these stores.</p>
      </div>
      <ul class="stockists__grid" role="list">{STOCKIST_CARDS}</ul>
    </div>
  </section>

  <section class="section" id="enquiry" aria-labelledby="enquiry-title">
    <div class="wrap contact__grid">
      <div class="contact__aside">
        {lines("Ask for", "wholesale prices", id_="enquiry-title", cls="h2 h2--xl")}
        <p class="lede" data-fade>Tell us a little about your business and what you need, and we&rsquo;ll get back to you with prices.</p>
      </div>
      <div data-fade>
        <!-- Same Formspree form as the contact page (xeagdwgd), told apart by the subject line. -->
        <form class="form" id="wholesale-form" action="https://formspree.io/f/xeagdwgd" method="POST" novalidate>
          <input type="hidden" name="_subject" value="New wholesale enquiry from the Noosa Food &amp; Coffee Co website">
          <input type="text" name="_gotcha" tabindex="-1" autocomplete="off" style="display:none" aria-hidden="true">
          <div class="form__row form__row--2">
            <div class="field">
              <label for="business">Business name</label>
              <input id="business" name="business" type="text" autocomplete="organization" required>
              <span class="field__error">Please add your business name.</span>
            </div>
            <div class="field">
              <label for="name">Contact name</label>
              <input id="name" name="name" type="text" autocomplete="name" required>
              <span class="field__error">Please add your name.</span>
            </div>
          </div>
          <div class="form__row form__row--2">
            <div class="field">
              <label for="phone">Phone</label>
              <input id="phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" required>
              <span class="field__error">Please add a phone number.</span>
            </div>
            <div class="field">
              <label for="email">Email</label>
              <input id="email" name="email" type="email" autocomplete="email" required>
              <span class="field__error">Please add a valid email address.</span>
            </div>
          </div>
          <div class="field">
            <label for="suburb">Suburb</label>
            <input id="suburb" name="suburb" type="text" autocomplete="address-level2" required>
            <span class="field__error">Please add your suburb.</span>
          </div>
          <fieldset class="checks">
            <legend>Which coffees? <small>(choose any)</small></legend>
            <div class="pills">{WHOLESALE_CHECKS}</div>
          </fieldset>
          <div class="field">
            <label for="quantity">Rough weekly quantity <small>(optional)</small></label>
            <input id="quantity" name="weekly_quantity" type="text">
          </div>
          <div class="field">
            <label for="message">Message <small>(optional)</small></label>
            <textarea id="message" name="message" rows="5"></textarea>
          </div>
          <div class="form__foot">
            <button class="btn btn--lg" type="submit"><span>Send enquiry</span> {ARROW}</button>
            <p class="form__status" role="status" aria-live="polite"></p>
          </div>
        </form>

        <div class="success" id="wholesale-success" tabindex="-1" hidden>
          <span class="success__tick"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12.5l5 5L20 6.5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg></span>
          <h2 class="h3">Thanks, your enquiry is on its way.</h2>
          <p>We&rsquo;ll get back to you with wholesale prices.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section delivery" aria-labelledby="faq-title">
    <div class="wrap delivery__grid">
      {lines("Common questions", id_="faq-title", cls="h2 h2--xl")}
      <dl class="spec" data-fade>
        <div><dt>Is there a minimum order?</dt><dd>No, there is no minimum order.</dd></div>
        <div><dt>How much does it cost?</dt><dd>Wholesale prices are on enquiry. Send us the form above and we&rsquo;ll reply with yours.</dd></div>
        <div><dt>Do you deliver to my area?</dt><dd>If you&rsquo;re between Gympie and Brisbane, yes. That includes Noosa and the Sunshine Coast.</dd></div>
        <div><dt>Which coffees can I order?</dt><dd>Sunrise Blend, Single Origin Brazilian, Single Origin Colombian and Decaf Colombian Tumbaga, all roasted in Noosa.</dd></div>
      </dl>
    </div>
  </section>
</main>
"""
PAGES["wholesale.html"] = (
    "Wholesale Coffee Supplier Noosa &amp; Sunshine Coast | Noosa Coffee Co",
    "Wholesale coffee for caf&eacute;s, restaurants and shops, roasted in Noosa by Noosa Coffee Co. No minimum order, delivered from Gympie to Brisbane. Ask for prices.",
    WHOLESALE)


# ---------- Shipping and returns ----------
RETURN_CONTACT = (f'contact us first at {" or ".join(CONTACT_LINKS)}.' if CONTACT_LINKS
                  else f'contact us first. <a class="link" href="./contact">Contact us {ARROW}</a>')
SHIPPING = f"""
<main id="main">
  <section class="section section--first policy" aria-labelledby="page-title">
    <div class="wrap delivery__grid">
      {lines("Shipping and returns", tag="h1", cls="h2 h2--xl", id_="page-title", intro=True)}
      <dl class="spec" data-intro data-fade>
        <div><dt>Shipping</dt><dd>We ship Australia wide for a {FLAT} flat rate, free on orders of {FREE_FROM} or more. Orders are posted within 2 business days.</dd></div>
        <div><dt>Change of mind</dt><dd>You can return unopened items within 14 days of delivery. You pay the return postage, and we issue your refund once we have received the order back.</dd></div>
        <div><dt>Damaged or faulty items</dt><dd>Contact us and we will replace or refund the item at our cost.</dd></div>
        <div><dt>Arranging a return</dt><dd>To arrange a return, {RETURN_CONTACT}</dd></div>
      </dl>
    </div>
  </section>
{CTA}
</main>
"""
PAGES["shipping-returns.html"] = (
    "Shipping &amp; Returns | Noosa Food &amp; Coffee Co",
    f"Australia wide shipping for a {FLAT} flat rate, free on orders of {FREE_FROM} or more, posted within 2 business days. Change of mind returns within 14 days of delivery.",
    SHIPPING)

import datetime
today = datetime.date.today().isoformat()
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{SITE + clean(pg)}</loc><lastmod>{today}</lastmod></url>\n" for pg in NAMES)
    + "</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8")

# Google Merchant Center feed: one row per coffee size, tab separated
FEED_COLUMNS = ["id", "title", "description", "link", "image_link", "price", "availability", "brand", "gtin", "condition", "google_product_category"]
feed = [FEED_COLUMNS] + [[
    c["option"]["sku"], c["name"], c["product"]["description"], SITE + clean(c["file"]), site_url(c["option"]["image"]),
    f'{c["option"]["price"] / 100:.2f} AUD', "in_stock", c["product"]["brand"], c["option"]["gtin"], "new",
    "Food, Beverages & Tobacco > Beverages > Coffee"] for c in COFFEE_PAGES]
(ROOT / "merchant-feed.tsv").write_text("".join("\t".join(row) + "\n" for row in feed), encoding="utf-8")


def write_page(page, html):
    """Pages in a folder reach the shared files one level up."""
    if "/" in page:
        html = html.replace('="./', '="../')
    out = ROOT / page
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("wrote", page)


for page, (title, desc, body) in PAGES.items():
    write_page(page, head(title, desc, page) + header(page) + body + footer())
