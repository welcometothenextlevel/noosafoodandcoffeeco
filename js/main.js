/* Noosa Food & Coffee Co — site behaviour (vanilla JS, no dependencies).
   Animation lives in js/motion.js; everything here works without it. */
(function () {
  "use strict";

  var doc = document.documentElement;
  doc.classList.add("js");

  var ARROW = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M1 8h13M9 3l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>';

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  // Pages inside a folder (coffee/...) carry data-root="../" so shared paths still resolve
  var BASE = doc.getAttribute("data-root") || "./";
  function rel(path) { return BASE + String(path).replace(/^\.\//, ""); }

  /* ---------- Header: compact logo once scrolled, hide on the way down ---------- */
  var header = document.querySelector(".site-header");
  var lastY = window.scrollY;
  function onScroll() {
    if (!header) return;
    var y = window.scrollY;
    header.classList.toggle("is-scrolled", y > 24);
    if (!document.body.classList.contains("menu-open")) {
      if (y > 320 && y > lastY + 4) header.classList.add("is-hidden");
      else if (y < lastY - 4 || y < 320) header.classList.remove("is-hidden");
    }
    lastY = y;
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });
  if (header) header.addEventListener("focusin", function () { header.classList.remove("is-hidden"); });

  /* ---------- Mobile menu ---------- */
  var closeMenu = null;
  var toggle = document.querySelector(".menu-toggle");
  var menu = document.getElementById("mobile-menu");
  if (toggle && menu) {
    var label = toggle.querySelector(".menu-toggle__label");
    var setOpen = function (open) {
      document.body.classList.toggle("menu-open", open);
      header.classList.toggle("menu-open", open);
      header.classList.remove("is-hidden");
      toggle.setAttribute("aria-expanded", String(open));
      if (label) label.textContent = open ? "Close" : "Menu";
      menu.inert = !open;
      if (open) {
        var first = menu.querySelector("a");
        if (first) first.focus();
      }
    };
    menu.inert = true;
    closeMenu = function () { if (toggle.getAttribute("aria-expanded") === "true") setOpen(false); };
    toggle.addEventListener("click", function () {
      setOpen(toggle.getAttribute("aria-expanded") !== "true");
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && toggle.getAttribute("aria-expanded") === "true") {
        setOpen(false);
        toggle.focus();
      }
    });
    menu.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });
    window.matchMedia("(min-width: 960px)").addEventListener("change", function (mq) {
      if (mq.matches) setOpen(false);
    });
  }

  /* ---------- Products (rendered from js/products.js) ---------- */
  var products = window.NFC_PRODUCTS || [];
  var SKUS = window.NFC_SKUS || {};
  var SHOP = window.NFC_SHOP || { freeShippingThreshold: 5500, flatShipping: 1700, CHECKOUT_ENDPOINT: "" };
  var MAX_QTY = 20;
  var money = (function () {
    var f = null;
    try { f = new Intl.NumberFormat("en-AU", { style: "currency", currency: "AUD", minimumFractionDigits: 2 }); } catch (e) {}
    return function (cents) { return f ? f.format(cents / 100) : "$" + (cents / 100).toFixed(2); };
  })();
  var MINUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10" stroke="currentColor" stroke-width="1.5"/></svg>';
  var PLUS = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10M8 3v10" stroke="currentColor" stroke-width="1.5"/></svg>';

  function byId(id) {
    for (var i = 0; i < products.length; i++) if (products[i].id === id) return products[i];
    return null;
  }
  function sellable(p) { return p.options.filter(function (o) { return !!o.sku; }); }
  function enquiryHref(p, option) {
    var q = "?product=" + encodeURIComponent(p.id);
    if (option) q += "&size=" + encodeURIComponent(option);
    return rel("contact") + q;
  }
  function clampQty(n) {
    n = parseInt(n, 10);
    if (isNaN(n) || n < 1) return 1;
    return Math.min(n, MAX_QTY);
  }
  function stepper(value, label, attrs) {
    return '<div class="qty"' + (attrs || "") + '>' +
      '<button class="qty__btn" type="button" data-step="-1" aria-label="Decrease ' + esc(label) + '">' + MINUS + "</button>" +
      '<input class="qty__input" type="number" inputmode="numeric" min="1" max="' + MAX_QTY + '" value="' + value + '" aria-label="' + esc(label) + '">' +
      '<button class="qty__btn" type="button" data-step="1" aria-label="Increase ' + esc(label) + '">' + PLUS + "</button>" +
    "</div>";
  }

  /* Card of a product that is not on sale yet (comingSoon in products.js):
     photo, notes and the price of each size, no Add to cart */
  function renderSoonCard(p) {
    var opts = p.options.filter(function (o) { return o.price; });
    var first = opts[0];
    if (!first) return "";
    return (
      '<article class="card card--shop card--soon" id="' + esc(p.id) + '" data-product="' + esc(p.id) + '">' +
        '<div class="card__media frame" data-veil><img src="' + esc(rel(first.image)) + '" alt="' + esc(first.alt) +
          '" width="1400" height="1400" loading="lazy" decoding="async"></div>' +
        '<div class="card__body" data-stagger>' +
          '<p class="card__brand">' + esc(p.brand) + "</p>" +
          '<h3 class="card__title">' + esc(p.name) + "</h3>" +
          '<p class="card__desc">' + esc(p.description) + "</p>" +
          '<dl class="card__prices">' +
            opts.map(function (o) { return "<div><dt>" + esc(o.label) + "</dt><dd>" + money(o.price) + "</dd></div>"; }).join("") +
          "</dl>" +
          '<p class="card__soon">Coming ' + esc(p.comingSoon) + "</p>" +
        "</div>" +
      "</article>"
    );
  }

  /* Shop card: photo, notes, size, price, quantity, Add to cart */
  function renderCard(p) {
    if (p.comingSoon) return renderSoonCard(p);
    var opts = sellable(p);
    if (!opts.length) return "";
    var first = opts[0];
    var name = "opt-" + p.id;
    var choose = opts.length > 1
      ? '<fieldset class="card__options"><legend>' + esc(p.optionLabel) + '</legend><div class="pills">' +
          opts.map(function (o, i) {
            return '<label class="pill"><input type="radio" name="' + name + '" value="' + esc(o.sku) + '"' + (i === 0 ? " checked" : "") +
              '><span>' + esc(o.label) + "</span></label>";
          }).join("") + "</div></fieldset>"
      : '<p class="card__size" data-sku="' + esc(first.sku) + '">' + esc(first.label) + "</p>";
    // Coffees have their own page per size: the photo and the name link to it
    var img = '<img src="' + esc(rel(first.image)) + '" alt="' + esc(first.alt) + '" width="1400" height="1400" loading="lazy" decoding="async" data-card-img>';
    var media = first.page
      ? '<a class="card__media frame" data-veil data-card-link href="' + esc(rel(first.page)) + '">' + img + "</a>"
      : '<div class="card__media frame" data-veil>' + img + "</div>";
    var title = first.page
      ? '<a class="card__link" data-card-link href="' + esc(rel(first.page)) + '">' + esc(p.name) + "</a>"
      : esc(p.name);
    return (
      '<article class="card card--shop" id="' + esc(p.id) + '" data-product="' + esc(p.id) + '">' +
        media +
        '<div class="card__body" data-stagger>' +
          '<p class="card__brand">' + esc(p.brand) + "</p>" +
          '<h3 class="card__title">' + title + "</h3>" +
          '<p class="card__desc">' + esc(p.description) + "</p>" +
          choose +
          '<div class="card__buy">' +
            '<p class="card__price" data-card-price>' + money(first.price) + "</p>" +
            '<div class="card__actions">' +
              stepper(1, "quantity of " + p.name) +
              '<button class="btn card__add" type="button" data-add><span>Add to cart</span></button>' +
            "</div>" +
          "</div>" +
        "</div>" +
      "</article>"
    );
  }

  document.querySelectorAll("[data-products]").forEach(function (mount) {
    var ids = mount.getAttribute("data-products").split(",");
    mount.innerHTML = ids.map(function (id) {
      var p = byId(id.trim());
      return p ? renderCard(p) : "";
    }).join("");
  });

  function cardSku(card) {
    var checked = card.querySelector('input[type="radio"]:checked');
    if (checked) return checked.value;
    var single = card.querySelector("[data-sku]");
    return single ? single.getAttribute("data-sku") : null;
  }

  // Size change: swap the photo, the price and the product page link
  document.addEventListener("change", function (e) {
    var input = e.target;
    if (input.type !== "radio") return;
    var card = input.closest(".card--shop");
    if (!card) return;
    var item = SKUS[input.value];
    if (!item) return;
    var img = card.querySelector("[data-card-img]");
    if (img) { img.src = rel(item.image); img.alt = item.alt || ""; }
    var price = card.querySelector("[data-card-price]");
    if (price) price.textContent = money(item.price);
    if (item.page) card.querySelectorAll("[data-card-link]").forEach(function (a) { a.setAttribute("href", rel(item.page)); });
  });

  // Quantity steppers (cards and cart lines)
  document.addEventListener("click", function (e) {
    var btn = e.target.closest(".qty__btn");
    if (!btn) return;
    var input = btn.parentNode.querySelector(".qty__input");
    var next = clampQty((parseInt(input.value, 10) || 1) + parseInt(btn.getAttribute("data-step"), 10));
    if (next === parseInt(input.value, 10)) return;
    input.value = next;
    input.dispatchEvent(new Event("change", { bubbles: true }));
  });
  document.addEventListener("change", function (e) {
    if (e.target.classList && e.target.classList.contains("qty__input")) e.target.value = clampQty(e.target.value);
  });

  /* ---------- Google Analytics 4 ecommerce (gtag is set up in every page's <head>) ----------
     item_id is the sku, the same id as in merchant-feed.tsv / Merchant Center. value is the
     items total (price × quantity), postage goes in "shipping", as GA4 recommends. */
  var PENDING_KEY = "ndl_pending_order";   // the cart as it was sent to Stripe
  var SENT_KEY = "ndl_purchases_sent";     // transaction ids already reported
  var CATEGORY = { "roasted-coffee": "Coffee", honey: "Honey", vanilla: "Vanilla" };
  function amount(cents) { return Math.round(cents) / 100; } // a number for GA4, not the "$30.00" text
  function gaItem(sku, qty) {
    var s = SKUS[sku];
    return {
      item_id: s.sku,
      item_name: s.name + " " + s.size,
      item_brand: s.brand,
      item_category: CATEGORY[s.category] || s.category,
      item_variant: s.size,
      price: amount(s.price),
      quantity: qty
    };
  }
  // GA4 holds events for about 5 seconds and sends them in one batch, so an event fired
  // just before leaving the page is lost. gtag sends its batch at once on "pagehide":
  // flush() raises that event on purpose (nothing else on the site listens for it).
  function flush() {
    var ev;
    try { ev = new PageTransitionEvent("pagehide", { persisted: false }); }
    catch (e) { ev = document.createEvent("Event"); ev.initEvent("pagehide", false, false); }
    try { window.dispatchEvent(ev); } catch (e) {}
  }
  // Send an event. opts.flush: send it now rather than in GA's next batch.
  // opts.then: runs once it is sent, or after 1.5s at the latest (blocked analytics must
  // never hold up the checkout).
  function track(name, params, opts) {
    opts = opts || {};
    var done = false;
    var go = function () { if (!done) { done = true; if (opts.then) opts.then(); } };
    if (typeof window.gtag === "function") {
      if (opts.flush || opts.then) {
        params.event_timeout = 1500;
        params.event_callback = function () {
          if (opts.flush) flush();
          window.setTimeout(go, 120); // the batch request is under way before we leave
        };
      }
      try { window.gtag("event", name, params); } catch (e) {}
    }
    if (opts.then) window.setTimeout(go, 1500);
  }

  /* ---------- Cart (localStorage: [{ id, qty }], prices always from products.js) ---------- */
  var CART_KEY = "nfcc_cart_v1";
  var cart = [];
  function sanitise(list) {
    var out = [], seen = {};
    (Array.isArray(list) ? list : []).forEach(function (l) {
      if (!l || !SKUS[l.id]) return;
      var q = clampQty(l.qty);
      if (seen[l.id] !== undefined) { out[seen[l.id]].qty = clampQty(out[seen[l.id]].qty + q); return; }
      seen[l.id] = out.length;
      out.push({ id: l.id, qty: q });
    });
    return out.slice(0, 20);
  }
  function loadCart() {
    try { cart = sanitise(JSON.parse(window.localStorage.getItem(CART_KEY) || "[]")); }
    catch (e) { cart = []; }
  }
  function saveCart() {
    try { window.localStorage.setItem(CART_KEY, JSON.stringify(cart)); } catch (e) {}
    renderCart();
  }
  function cartCount() { return cart.reduce(function (n, l) { return n + l.qty; }, 0); }
  function subtotal() { return cart.reduce(function (n, l) { return n + SKUS[l.id].price * l.qty; }, 0); }
  function postage(sub) { return sub >= SHOP.freeShippingThreshold ? 0 : SHOP.flatShipping; }
  function addToCart(sku, qty) {
    for (var i = 0; i < cart.length; i++) {
      if (cart[i].id === sku) { cart[i].qty = clampQty(cart[i].qty + qty); saveCart(); return; }
    }
    if (cart.length >= 20) return;
    cart.push({ id: sku, qty: clampQty(qty) });
    saveCart();
  }
  function setQty(sku, qty) {
    cart.forEach(function (l) { if (l.id === sku) l.qty = clampQty(qty); });
    saveCart();
  }
  function removeLine(sku) {
    cart = cart.filter(function (l) { return l.id !== sku; });
    saveCart();
  }

  var drawer = document.getElementById("cart");
  var cartBtn = document.querySelector("[data-cart-open]");
  var panel = drawer && drawer.querySelector(".cart__panel");
  var linesEl = drawer && drawer.querySelector("[data-cart-lines]");
  var addedEl = drawer && drawer.querySelector("[data-cart-added]");
  var msgEl = drawer && drawer.querySelector("[data-cart-msg]");
  var checkoutBtn = drawer && drawer.querySelector("[data-checkout]");
  var addedTimer = null;

  function renderCart() {
    var count = cartCount();
    if (cartBtn) {
      var badge = cartBtn.querySelector("[data-cart-count]");
      badge.textContent = count;
      badge.hidden = count === 0;
      cartBtn.setAttribute("aria-label", count ? "Cart, " + count + (count === 1 ? " item" : " items") : "Cart, empty");
    }
    if (!drawer) return;
    var empty = cart.length === 0;
    drawer.classList.toggle("is-empty", empty);

    // Keep focus on the same control after re-rendering a line
    var active = document.activeElement;
    var focusKey = active && active.closest && active.closest("[data-line]") ?
      [active.closest("[data-line]").getAttribute("data-line"), active.getAttribute("data-step") || (active.classList.contains("qty__input") ? "input" : active.getAttribute("data-remove") !== null ? "remove" : "")] : null;

    linesEl.innerHTML = cart.map(function (l) {
      var it = SKUS[l.id];
      return '<li class="cart-line" data-line="' + esc(l.id) + '">' +
        '<img class="cart-line__img" src="' + esc(rel(it.image)) + '" alt="" width="1400" height="1400" loading="lazy" decoding="async">' +
        '<div class="cart-line__info">' +
          '<p class="cart-line__name">' + esc(it.name) + "</p>" +
          '<p class="cart-line__meta">' + esc(it.size) + " &middot; " + money(it.price) + "</p>" +
          '<div class="cart-line__row">' +
            stepper(l.qty, "quantity of " + it.name + " " + it.size) +
            '<button class="cart-line__remove" type="button" data-remove>Remove<span class="visually-hidden"> ' + esc(it.name + " " + it.size) + "</span></button>" +
          "</div>" +
        "</div>" +
        '<p class="cart-line__total">' + money(it.price * l.qty) + "</p>" +
      "</li>";
    }).join("");

    if (focusKey) {
      var line = linesEl.querySelector('[data-line="' + focusKey[0] + '"]');
      var target = null;
      if (line) {
        if (focusKey[1] === "input") target = line.querySelector(".qty__input");
        else if (focusKey[1] === "remove") target = null;
        else if (focusKey[1]) target = line.querySelector('[data-step="' + focusKey[1] + '"]');
      }
      if (target) target.focus();
      else if (panel && drawer.classList.contains("is-open")) (linesEl.querySelector(".qty__btn") || drawer.querySelector(".cart__close")).focus();
    }

    var sub = subtotal(), ship = postage(sub), left = SHOP.freeShippingThreshold - sub;
    drawer.querySelector("[data-cart-ship-text]").innerHTML = left > 0
      ? "Spend <strong>" + money(left) + "</strong> more for free postage"
      : "You&rsquo;ve unlocked free postage";
    drawer.querySelector("[data-cart-bar]").style.transform = "scaleX(" + Math.min(1, sub / SHOP.freeShippingThreshold) + ")";
    drawer.querySelector("[data-cart-sub]").textContent = money(sub);
    drawer.querySelector("[data-cart-post]").textContent = ship ? money(ship) : "Free";
    drawer.querySelector("[data-cart-total]").textContent = money(sub + ship);
    if (empty && msgEl) msgEl.hidden = true;
  }

  if (linesEl) {
    linesEl.addEventListener("change", function (e) {
      var line = e.target.closest("[data-line]");
      if (line && e.target.classList.contains("qty__input")) setQty(line.getAttribute("data-line"), e.target.value);
    });
    linesEl.addEventListener("click", function (e) {
      var rm = e.target.closest("[data-remove]");
      if (rm) removeLine(rm.closest("[data-line]").getAttribute("data-line"));
    });
  }

  /* Drawer open / close, focus trap, scroll lock */
  var lastFocus = null;
  function lockScroll(on) {
    var lenis = window.__nfcMotion && window.__nfcMotion.lenis;
    if (on) {
      var sb = window.innerWidth - doc.clientWidth;
      document.body.style.paddingRight = sb > 0 ? sb + "px" : "";
      doc.classList.add("cart-lock");
      if (lenis) lenis.stop();
    } else {
      doc.classList.remove("cart-lock");
      document.body.style.paddingRight = "";
      if (lenis) lenis.start();
    }
  }
  function openCart() {
    if (!drawer || drawer.classList.contains("is-open")) return;
    if (closeMenu) closeMenu();
    lastFocus = document.activeElement;
    drawer.inert = false;
    drawer.classList.add("is-open");
    track("view_cart", {
      currency: "AUD",
      value: amount(subtotal()),
      items: cart.map(function (l) { return gaItem(l.id, l.qty); })
    });
    if (cartBtn) cartBtn.setAttribute("aria-expanded", "true");
    lockScroll(true);
    window.setTimeout(function () { drawer.querySelector(".cart__close").focus({ preventScroll: true }); }, 30);
  }
  function closeCart() {
    if (!drawer || !drawer.classList.contains("is-open")) return;
    drawer.classList.remove("is-open");
    drawer.inert = true;
    if (cartBtn) cartBtn.setAttribute("aria-expanded", "false");
    lockScroll(false);
    var back = cartBtn && cartBtn.offsetParent !== null ? cartBtn : lastFocus;
    if (back && back.focus) back.focus({ preventScroll: true });
  }
  if (drawer) {
    drawer.inert = true;
    drawer.addEventListener("click", function (e) {
      if (e.target.closest("[data-cart-close]")) { closeCart(); return; }
      if (e.target.closest("a")) closeCart(); // links to the shop or contact page
    });
    drawer.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      var f = Array.prototype.filter.call(
        panel.querySelectorAll('a[href], button:not([disabled]), input, [tabindex]:not([tabindex="-1"])'),
        function (el) { return el.offsetParent !== null && !el.closest("[hidden]"); }
      );
      if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }
  if (cartBtn) cartBtn.addEventListener("click", openCart);
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && drawer && drawer.classList.contains("is-open")) closeCart();
  });

  // Add to cart from a card or a product page
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-add]");
    if (!btn) return;
    var card = btn.closest("[data-product]");
    var sku = cardSku(card);
    if (!sku || !SKUS[sku]) return;
    var qtyInput = card.querySelector(".qty__input");
    var qty = clampQty(qtyInput ? qtyInput.value : 1);
    addToCart(sku, qty);
    track("add_to_cart", { currency: "AUD", value: amount(SKUS[sku].price * qty), items: [gaItem(sku, qty)] });
    if (qtyInput) qtyInput.value = 1;
    if (addedEl) {
      addedEl.textContent = "Added to cart: " + SKUS[sku].name + " " + SKUS[sku].size + (qty > 1 ? " × " + qty : "");
      addedEl.hidden = false;
      window.clearTimeout(addedTimer);
      addedTimer = window.setTimeout(function () { addedEl.hidden = true; }, 4000);
    }
    if (cartBtn) { cartBtn.classList.remove("is-bumped"); void cartBtn.offsetWidth; cartBtn.classList.add("is-bumped"); }
    openCart();
  });

  // Checkout: send skus and quantities only, the Worker prices everything
  function checkoutFallback() {
    msgEl.hidden = false;
    msgEl.querySelector("[data-cart-msg-text]").textContent = "Online checkout is being set up. Please contact us to place your order.";
  }
  if (checkoutBtn) {
    checkoutBtn.addEventListener("click", function () {
      if (!cart.length) return;
      msgEl.hidden = true;
      var endpoint = (SHOP.CHECKOUT_ENDPOINT || "").trim();
      if (!endpoint || !window.fetch) { checkoutFallback(); return; }
      var label = checkoutBtn.querySelector("span");
      checkoutBtn.disabled = true;
      checkoutBtn.setAttribute("aria-busy", "true");
      label.textContent = "Opening secure checkout…";
      var reset = function () {
        checkoutBtn.disabled = false;
        checkoutBtn.removeAttribute("aria-busy");
        label.textContent = "Checkout";
      };
      var ctrl = window.AbortController ? new AbortController() : null;
      var timer = window.setTimeout(function () { if (ctrl) ctrl.abort(); }, 20000);
      fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ items: cart.map(function (l) { return { id: l.id, qty: l.qty }; }) }),
        signal: ctrl ? ctrl.signal : undefined
      })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
        .then(function (data) {
          window.clearTimeout(timer);
          if (data && typeof data.url === "string" && /^https:\/\/checkout\.stripe\.com\//.test(data.url)) {
            var items = cart.map(function (l) { return gaItem(l.id, l.qty); });
            var sub = subtotal();
            // Kept for the thank-you page, which reports the purchase
            try {
              window.localStorage.setItem(PENDING_KEY, JSON.stringify({
                items: items, value: amount(sub), shipping: amount(postage(sub)),
                total: amount(sub + postage(sub)), currency: "AUD", created: Date.now()
              }));
            } catch (e) {}
            track("begin_checkout", { currency: "AUD", value: amount(sub), items: items }, {
              flush: true,
              then: function () { window.location.href = data.url; }
            });
          } else { reset(); checkoutFallback(); }
        })
        .catch(function () { window.clearTimeout(timer); reset(); checkoutFallback(); });
    });
  }

  // Thank-you page: the order went through, empty the cart
  if (document.querySelector("[data-clear-cart]")) { cart = []; saveCart(); }

  // Thank-you page: report the purchase once, from the order saved before Stripe.
  // No saved order (a direct visit, another device): the page shows, nothing is sent.
  if (document.querySelector("[data-purchase]")) {
    (function () {
      var order = null, sent = [];
      try { order = JSON.parse(window.localStorage.getItem(PENDING_KEY) || "null"); } catch (e) {}
      try { sent = JSON.parse(window.localStorage.getItem(SENT_KEY) || "[]"); } catch (e) {}
      if (!Array.isArray(sent)) sent = [];
      if (!order || !Array.isArray(order.items) || !order.items.length) return;
      var sid = new URLSearchParams(window.location.search).get("session_id") || "";
      var id = /^cs_(live|test)_[A-Za-z0-9]+$/.test(sid) ? sid
        : "NFC-" + Date.now().toString(36).toUpperCase() + "-" + Math.random().toString(36).slice(2, 8).toUpperCase();
      // Orders saved more than two days ago are stale (checkout abandoned), skip them
      var fresh = typeof order.created === "number" && Date.now() - order.created < 2 * 864e5;
      if (fresh && sent.indexOf(id) === -1) {
        track("purchase", {
          transaction_id: id,
          currency: "AUD",
          value: order.value,
          shipping: order.shipping,
          items: order.items
        }, { flush: true }); // sent at once, in case the customer leaves within seconds
        sent.push(id);
        try { window.localStorage.setItem(SENT_KEY, JSON.stringify(sent.slice(-20))); } catch (e) {}
      }
      try { window.localStorage.removeItem(PENDING_KEY); } catch (e) {}
    })();
  }

  // Keep tabs in step
  window.addEventListener("storage", function (e) { if (e.key === CART_KEY) { loadCart(); renderCart(); } });
  window.addEventListener("pageshow", function (e) { if (e.persisted) { loadCart(); renderCart(); } });

  loadCart();
  renderCart();

  // Product page: view_item
  var productBuy = document.querySelector(".product__buy[data-sku]");
  if (productBuy && SKUS[productBuy.getAttribute("data-sku")]) {
    var viewed = productBuy.getAttribute("data-sku");
    track("view_item", { currency: "AUD", value: amount(SKUS[viewed].price), items: [gaItem(viewed, 1)] });
  }
  window.__nfcCart = { open: openCart, close: closeCart, add: addToCart, items: function () { return cart.slice(); } };

  /* ---------- Contact form ---------- */
  var form = document.getElementById("enquiry-form");
  if (form) {
    var productSel = form.querySelector("#product");
    var sizeSel = form.querySelector("#size");
    var sizeLabel = form.querySelector("label[for='size']");
    var message = form.querySelector("#message");
    var extra = window.NFC_ENQUIRY_EXTRA || {};

    var optionsFor = function (enquiry) {
      // Merge the options of every product that maps to this enquiry type
      var label = "Size", seen = {}, list = [];
      products.forEach(function (p) {
        if (p.enquiry !== enquiry) return;
        label = p.optionLabel;
        p.options.forEach(function (o) {
          if (!seen[o.label]) { seen[o.label] = 1; list.push(o.label); }
        });
      });
      if (!list.length && extra[enquiry]) {
        label = extra[enquiry].optionLabel;
        list = extra[enquiry].options.map(function (o) { return o.label; });
      }
      return { label: label, list: list };
    };

    var fillSizes = function (selected) {
      var o = optionsFor(productSel.value);
      sizeLabel.innerHTML = esc(o.label) + " <small>(optional)</small>";
      sizeSel.innerHTML = '<option value="">' + (o.list.length ? "Not sure yet" : "Tell us in your message") + "</option>" +
        o.list.map(function (v) {
          return '<option value="' + esc(v) + '"' + (v === selected ? " selected" : "") + ">" + esc(v) + "</option>";
        }).join("");
      sizeSel.disabled = !o.list.length;
    };

    var params = new URLSearchParams(window.location.search);
    var pid = params.get("product");
    var chosen = params.get("size");
    var p = pid ? byId(pid) : null;
    if (p) {
      productSel.value = p.enquiry;
      if (!message.value && p.category === "pantry") {
        message.value = "I'm interested in " + p.name.toLowerCase() + ".";
      } else if (!message.value && (p.category === "roasted-coffee" || p.category === "vanilla")) {
        message.value = "I'm interested in " + p.name + (chosen ? " (" + chosen + ")" : "") + ".";
      }
    } else if (pid === "bulk") {
      productSel.value = "Bulk / café order";
    }
    fillSizes(chosen);
    productSel.addEventListener("change", function () { fillSizes(); });

    handleForm(form, document.getElementById("form-success"));
  }

  /* ---------- Wholesale form ---------- */
  var wholesale = document.getElementById("wholesale-form");
  if (wholesale) handleForm(wholesale, document.getElementById("wholesale-success"));

  /* Shared by both forms: validate, send to Formspree, swap the form for the success message */
  function formData(form) {
    var data = new FormData(form), seen = {};
    // Several ticked boxes with one name arrive as one readable line
    form.querySelectorAll('input[type="checkbox"]:checked').forEach(function (c) {
      if (!seen[c.name]) { seen[c.name] = 1; data.set(c.name, data.getAll(c.name).join(", ")); }
    });
    return data;
  }
  function handleForm(form, success) {
    var status = form.querySelector(".form__status");
    var submit = form.querySelector("button[type='submit']");
    var submitLabel = submit.querySelector("span");
    var submitText = submitLabel.textContent;

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.checkValidity()) { form.reportValidity(); return; }
      status.textContent = "";
      submit.disabled = true;
      submitLabel.textContent = "Sending…";

      var done = function () {
        form.hidden = true;
        success.hidden = false;
        success.classList.add("is-shown");
        success.focus({ preventScroll: true });
        success.scrollIntoView({ behavior: "smooth", block: "center" });
      };

      fetch(form.action, { method: "POST", body: formData(form), headers: { Accept: "application/json" } })
        .then(function (r) {
          if (!r.ok) throw new Error("Request failed");
          done();
        })
        .catch(function () {
          status.textContent = "Sorry, that didn't go through. Please try again in a moment.";
          submit.disabled = false;
          submitLabel.textContent = submitText;
        });
    });
  }

  /* ---------- Footer year ---------- */
  document.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });
})();
